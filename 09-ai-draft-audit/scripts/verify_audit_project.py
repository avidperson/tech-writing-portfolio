#!/usr/bin/env python3
"""
Automated deliverable, link, PDF, and Case Study word-count verifier for 09-ai-draft-audit.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "01-raw-ai-draft.md",
    "02-audit-comparison.md",
    "03-final-retrieval-ready-guide.md",
    "report/audit-comparison.html",
    "report/styles.css",
    "report/audit-comparison.pdf",
    "scripts/build_report.py",
    "scripts/verify_audit_project.py",
    "README.md",
]

FORBIDDEN_PHRASES = [
    "lorem ipsum",
    "[insert screenshot]",
    "mastered",
    "industry-leading",
    "world-class",
]


class HtmlRefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        amap = dict(attrs)
        if tag in ("a", "link") and amap.get("href"):
            self.refs.append(amap["href"])
        elif tag in ("img", "script") and amap.get("src"):
            self.refs.append(amap["src"])


def strip_fences(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def main() -> int:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        p = PROJECT_ROOT / rel
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"Missing or empty deliverable: {rel}")

    pdf_path = PROJECT_ROOT / "report" / "audit-comparison.pdf"
    if pdf_path.is_file() and not pdf_path.read_bytes().startswith(b"%PDF-"):
        errors.append("report/audit-comparison.pdf does not have a valid %PDF- header")

    # Verify HTML local asset links
    html_path = PROJECT_ROOT / "report" / "audit-comparison.html"
    if html_path.is_file():
        parser = HtmlRefParser()
        parser.feed(html_path.read_text(encoding="utf-8"))
        for ref in parser.refs:
            r = ref.strip()
            if not r or r.startswith(("http://", "https://", "data:", "mailto:", "#")):
                continue
            target = (html_path.parent / unquote(urldefrag(r)[0])).resolve()
            if not target.is_file():
                errors.append(f"[report/audit-comparison.html] Broken asset link: '{r}'")

    # Verify Markdown relative links and forbidden terms
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    md_files = sorted(PROJECT_ROOT.glob("*.md"))
    for md_file in md_files:
        raw = md_file.read_text(encoding="utf-8")
        low = raw.lower()
        for bad in FORBIDDEN_PHRASES:
            if bad in low:
                errors.append(f"[{md_file.name}] Forbidden phrase detected: '{bad}'")
        if re.search(r"\btbd\b", low):
            errors.append(f"[{md_file.name}] Forbidden placeholder 'TBD' detected")

        for match in md_link_re.findall(strip_fences(raw)):
            target = match.strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            part = unquote(target.split("#")[0])
            if part and not (md_file.parent / part).resolve().exists():
                errors.append(f"[{md_file.name}] Broken Markdown link: '{target}'")

    # Verify README.md 5-part Case Study Header (150-200 words)
    readme_text = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    for heading in [
        "### Project Goal & Audience",
        "### Scope & Ownership",
        "### Tools & Workflow",
        "### Key Editorial Decisions",
        "### Deliverable Links",
    ]:
        if heading not in readme_text:
            errors.append(f"[README.md] Missing Case Study subsection: {heading}")

    m = re.search(r"## Case Study\s+(.*?)\n---", readme_text, flags=re.S)
    if not m:
        errors.append("[README.md] Missing '## Case Study' section")
    else:
        words = len(re.sub(r"^###\s+", "", m.group(1), flags=re.M).split())
        print(f"README.md Case Study Header word count: {words} words (150-200)")
        if not (150 <= words <= 200):
            errors.append(f"[README.md] Case Study word count {words} outside 150-200")

    # Verify all 12 defect IDs AUD-01..AUD-12 appear in both Markdown and HTML comparison reports
    audit_md = (PROJECT_ROOT / "02-audit-comparison.md").read_text(encoding="utf-8")
    audit_html = html_path.read_text(encoding="utf-8")
    for idx in range(1, 13):
        code = f"AUD-{idx:02d}"
        if code not in audit_md:
            errors.append(f"[02-audit-comparison.md] Missing defect ID {code}")
        if code not in audit_html:
            errors.append(f"[report/audit-comparison.html] Missing defect ID {code}")

    if errors:
        print("\nAUDIT FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"Verified {len(REQUIRED_FILES)} deliverables, {len(md_files)} Markdown files, 12 defect IDs, and PDF output.")
    print("ALL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
