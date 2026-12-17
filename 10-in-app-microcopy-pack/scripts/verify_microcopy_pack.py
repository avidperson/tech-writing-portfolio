"""Automated verification suite for 10-in-app-microcopy-pack.

Validates:
1. All 3 SVG mockups are valid XML with viewBox, role="img", <title>, and <desc>.
2. All 3 PNG previews exist with exact 2x high-DPI dimensions.
3. Compiled showcase PDF exists and contains expected pages.
4. microcopy-matrix.md contains 10 tooltip/empty-state items + 6 What/Why/Next
   error-recovery items, with exact character counts strictly <= stated max limits.
5. onboarding-checklist.md contains exactly 5 actionable steps.
6. showcase/index.html meets structural accessibility checks, embeds all 3 SVGs
   and 16 matrix rows, has 0 broken relative links, and showcase/app.js passes syntax check.
7. Zero forbidden placeholder tokens or inflated promotional copy.
8. README.md opens with a 150-200-word 5-part Case Study Header.
"""

from __future__ import annotations

import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "mockups" / "svg"
PNG_DIR = ROOT / "mockups" / "png"
SHOWCASE_DIR = ROOT / "showcase"

EXPECTED_MOCKUPS = [
    ("01-dashboard-empty-states", 2080, 1240),
    ("02-edit-folder-tooltips", 2080, 1240),
    ("03-error-recovery-alerts", 2080, 1320),
]

REQUIRED_CASE_STUDY_SUBSECTIONS = [
    "### Project Goal & Audience",
    "### Scope & Ownership",
    "### Tools & Workflow",
    "### Key Editorial Decisions",
    "### Deliverable Links",
]

FORBIDDEN_PATTERNS = [
    r"\bTBD\b",
    r"Lorem ipsum",
    r"\[Insert Screenshot\]",
    r"\bmastered\b",
    r"\bindustry-leading\b",
    r"\bworld-class\b",
]


class ShowcaseParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.h1_count = 0
        self.has_main = False
        self.has_nav = False
        self.has_footer = False
        self.has_caption = False
        self.col_scopes = 0
        self.row_scopes = 0
        self.tooltip_rows = 0
        self.error_rows = 0
        self.hrefs: list[str] = []
        self.srcs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "h1":
            self.h1_count += 1
        elif tag == "main":
            self.has_main = True
        elif tag == "nav":
            self.has_nav = True
        elif tag == "footer":
            self.has_footer = True
        elif tag == "caption":
            self.has_caption = True
        elif tag == "th":
            if a.get("scope") == "col":
                self.col_scopes += 1
            elif a.get("scope") == "row":
                self.row_scopes += 1
        elif tag == "tr":
            if a.get("data-kind") == "tooltip":
                self.tooltip_rows += 1
            elif a.get("data-kind") == "error":
                self.error_rows += 1
        if a.get("href"):
            self.hrefs.append(a["href"])
        if a.get("src"):
            self.srcs.append(a["src"])


def check_svgs_and_pngs(errors: list[str]) -> None:
    ns = {"svg": "http://www.w3.org/2000/svg"}
    for stem, exp_w, exp_h in EXPECTED_MOCKUPS:
        svg_path = SVG_DIR / f"{stem}.svg"
        png_path = PNG_DIR / f"{stem}.png"
        if not svg_path.exists():
            errors.append(f"Missing SVG: {svg_path.relative_to(ROOT)}")
        else:
            root = ET.parse(svg_path).getroot()
            if not root.attrib.get("viewBox"):
                errors.append(f"{svg_path.name} missing viewBox")
            if root.attrib.get("role") != "img":
                errors.append(f"{svg_path.name} missing role='img'")
            if root.find("svg:title", ns) is None or root.find("svg:desc", ns) is None:
                errors.append(f"{svg_path.name} missing <title> or <desc>")

        if not png_path.exists():
            errors.append(f"Missing PNG: {png_path.relative_to(ROOT)}")
        else:
            raw = png_path.read_bytes()
            if raw[:8] != b"\x89PNG\r\n\x1a\n":
                errors.append(f"{png_path.name} invalid PNG signature")
            else:
                w, h = struct.unpack(">II", raw[16:24])
                if (w, h) != (exp_w, exp_h):
                    errors.append(f"{png_path.name} dimensions {w}x{h} != {exp_w}x{exp_h}")
                else:
                    print(f"PASS: {png_path.relative_to(ROOT)} ({w}x{h})")


def check_pdf(errors: list[str]) -> None:
    pdf_path = SHOWCASE_DIR / "in-app-microcopy-pack.pdf"
    if not pdf_path.exists():
        errors.append("Missing showcase/in-app-microcopy-pack.pdf")
        return
    data = pdf_path.read_bytes()
    if not data.startswith(b"%PDF-"):
        errors.append("showcase/in-app-microcopy-pack.pdf invalid PDF header")
        return
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    if pages < 1:
        errors.append("showcase/in-app-microcopy-pack.pdf has 0 pages")
    else:
        print(f"PASS: {pdf_path.relative_to(ROOT)} ({len(data):,} bytes, {pages} pages)")


def check_matrix_and_checklist(errors: list[str]) -> None:
    matrix = (ROOT / "microcopy-matrix.md").read_text(encoding="utf-8")
    tooltip_ids = re.findall(r"^\|\s*\*\*`\[(\d+)\]`\*\*\s*\|", matrix, flags=re.MULTILINE)
    if len(tooltip_ids) != 16:
        errors.append(f"microcopy-matrix.md has {len(tooltip_ids)} rows (expected 16)")

    # Verify character budgets for every row
    row_lines = [ln for ln in matrix.splitlines() if ln.startswith("| **`[")]
    for ln in row_lines:
        cols = [c.strip() for c in ln.strip("|").split("|")]
        if len(cols) < 6:
            errors.append(f"Malformed matrix row: {ln[:60]}")
            continue
        cid = cols[0]
        revised_col = cols[3]
        budget_col = cols[4]
        m_budget = re.search(r"(\d+)\s*/\s*(\d+)", budget_col)
        if not m_budget:
            errors.append(f"{cid} missing character budget in {budget_col!r}")
            continue
        stated_len, max_len = int(m_budget.group(1)), int(m_budget.group(2))

        # Extract plain copy for exact length check
        m_plain = re.search(r"Plain copy:\s*`([^`]+)`", revised_col)
        if m_plain:
            plain_text = m_plain.group(1)
            for req in ("**What:**", "**Why:**", "**Next:**"):
                if req not in revised_col:
                    errors.append(f"{cid} error-recovery row missing {req}")
        else:
            plain_text = revised_col.strip("`")

        actual_len = len(plain_text)
        if actual_len > max_len:
            errors.append(f"{cid} revised copy exceeds max chars ({actual_len} > {max_len})")
        if actual_len != stated_len:
            errors.append(f"{cid} stated length {stated_len} != actual length {actual_len}")

    checklist = (ROOT / "onboarding-checklist.md").read_text(encoding="utf-8")
    steps = re.findall(r"^\|\s*\*\*(\d+)\*\*\s*\|", checklist, flags=re.MULTILINE)
    if steps != ["1", "2", "3", "4", "5"]:
        errors.append(f"onboarding-checklist.md steps {steps} != ['1','2','3','4','5']")


def check_html_js_and_links(errors: list[str]) -> None:
    html_path = SHOWCASE_DIR / "index.html"
    js_path = SHOWCASE_DIR / "app.js"
    html_text = html_path.read_text(encoding="utf-8")
    parser = ShowcaseParser()
    parser.feed(html_text)

    if parser.h1_count != 1:
        errors.append(f"showcase/index.html has {parser.h1_count} <h1> elements (expected 1)")
    if not (parser.has_main and parser.has_nav and parser.has_footer and parser.has_caption):
        errors.append("showcase/index.html missing required semantic landmark or table <caption>")
    if parser.col_scopes < 6 or parser.row_scopes != 16:
        errors.append(f"showcase/index.html scopes invalid (col={parser.col_scopes}, row={parser.row_scopes})")
    if parser.tooltip_rows != 10 or parser.error_rows != 6:
        errors.append(
            f"showcase/index.html row counts invalid (tooltip={parser.tooltip_rows}, error={parser.error_rows})"
        )

    for target in parser.hrefs + parser.srcs:
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        rel = target.split("#", 1)[0]
        if not (html_path.parent / rel).resolve().exists():
            errors.append(f"Broken HTML link/asset {target!r} in showcase/index.html")

    res = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
    if res.returncode != 0:
        errors.append(f"JS syntax check failed for showcase/app.js: {res.stderr.strip()}")

    for md in [
        ROOT / "README.md",
        ROOT / "microcopy-matrix.md",
        ROOT / "onboarding-checklist.md",
    ]:
        text = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                errors.append(f"Forbidden token {pat!r} in {md.relative_to(ROOT)}")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if not (md.parent / rel).resolve().exists():
                errors.append(f"Broken Markdown link {target!r} in {md.relative_to(ROOT)}")

    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, html_text, flags=re.IGNORECASE):
            errors.append(f"Forbidden token {pat!r} in showcase/index.html")


def check_readme_case_study(errors: list[str]) -> int:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(r"## Case Study\s*(.*?)(?:\n---|\n## |\Z)", readme, flags=re.DOTALL)
    if not m:
        errors.append("README.md missing '## Case Study' section")
        return 0
    block = m.group(1)
    for sub in REQUIRED_CASE_STUDY_SUBSECTIONS:
        if sub not in block:
            errors.append(f"README.md Case Study missing subsection: {sub}")
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", block)
    plain = re.sub(r"[#`*·|]", " ", plain)
    words = [w for w in plain.split() if re.search(r"[A-Za-z0-9]", w)]
    count = len(words)
    if not (150 <= count <= 200):
        errors.append(f"README.md Case Study word count is {count} (must be 150-200)")
    return count


def main() -> int:
    errors: list[str] = []
    check_svgs_and_pngs(errors)
    check_pdf(errors)
    check_matrix_and_checklist(errors)
    check_html_js_and_links(errors)
    wc = check_readme_case_study(errors)
    print(f"README.md Case Study Header word count: {wc} words (required: 150-200)")

    if errors:
        print("\nFAILURES DETECTED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nALL MICROCOPY, MOCKUP, CHARACTER-BUDGET, PDF, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
