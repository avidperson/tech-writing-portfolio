#!/usr/bin/env python3
"""
Automated validator for 05-visual-architecture-pack:
- Validates all 3 SVGs (well-formed XML, viewBox, <title>, <desc>).
- Validates all 3 rendered PNG previews (PNG signature and 2x pixel dimensions).
- Validates reference-card/quick-start-reference-card.pdf (%PDF- signature and exact 2-page count).
- Validates internal Markdown/HTML links, zero forbidden tokens, and README Case Study word count.
"""

from __future__ import annotations

import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_DIAGRAMS = [
    ("01-system-architecture", 2000, 1160),
    ("02-sync-discovery-pipeline", 2000, 1120),
    ("03-conflict-decision-tree", 2000, 1160),
]

FORBIDDEN = ["lorem ipsum", "[insert screenshot]", "mastered", "industry-leading", "world-class"]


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


def count_pdf_pages(pdf_bytes: bytes) -> int:
    # Match `/Type /Page` entries (excluding `/Type /Pages`)
    return len(re.findall(rb"/Type\s*/Page(?!s)\b", pdf_bytes))


def main() -> int:
    errors: list[str] = []
    svg_ns = "{http://www.w3.org/2000/svg}"

    # 1. Verify all 3 SVGs and PNGs
    for stem, exp_w, exp_h in EXPECTED_DIAGRAMS:
        svg_path = PROJECT_ROOT / "diagrams" / "svg" / f"{stem}.svg"
        png_path = PROJECT_ROOT / "diagrams" / "png" / f"{stem}.png"

        if not svg_path.is_file():
            errors.append(f"Missing SVG: {svg_path}")
        else:
            try:
                root = ET.parse(svg_path).getroot()
                if not root.attrib.get("viewBox"):
                    errors.append(f"SVG missing viewBox: {svg_path.name}")
                title = root.find(f"{svg_ns}title")
                desc = root.find(f"{svg_ns}desc")
                if title is None or not (title.text or "").strip():
                    errors.append(f"SVG missing <title>: {svg_path.name}")
                if desc is None or not (desc.text or "").strip():
                    errors.append(f"SVG missing <desc>: {svg_path.name}")
            except ET.ParseError as exc:
                errors.append(f"Invalid SVG XML in {svg_path.name}: {exc}")

        if not png_path.is_file():
            errors.append(f"Missing PNG preview: {png_path}")
        else:
            raw = png_path.read_bytes()
            if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
                errors.append(f"Invalid PNG signature: {png_path.name}")
            else:
                w, h = struct.unpack(">II", raw[16:24])
                if (w, h) != (exp_w, exp_h):
                    errors.append(f"{png_path.name} dimensions {w}x{h} != expected {exp_w}x{exp_h}")
                else:
                    print(f"PASS: diagrams/png/{png_path.name} ({w}x{h})")

    # 2. Verify 2-page PDF
    pdf_path = PROJECT_ROOT / "reference-card" / "quick-start-reference-card.pdf"
    if not pdf_path.is_file():
        errors.append("Missing compiled PDF: reference-card/quick-start-reference-card.pdf")
    else:
        pdf_bytes = pdf_path.read_bytes()
        if not pdf_bytes.startswith(b"%PDF-"):
            errors.append("quick-start-reference-card.pdf invalid %PDF- header")
        pages = count_pdf_pages(pdf_bytes)
        print(f"Compiled PDF page count: {pages} (expected 2)")
        if pages != 2:
            errors.append(f"PDF page count is {pages}; expected exactly 2 pages")

    # 3. Verify HTML references in quick-start-reference-card.html
    html_path = PROJECT_ROOT / "reference-card" / "quick-start-reference-card.html"
    if not html_path.is_file():
        errors.append("Missing reference-card/quick-start-reference-card.html")
    else:
        p = HtmlRefParser()
        p.feed(html_path.read_text(encoding="utf-8"))
        for ref in p.refs:
            r = ref.strip()
            if not r or r.startswith(("http://", "https://", "data:", "mailto:", "#")):
                continue
            target = (html_path.parent / unquote(urldefrag(r)[0])).resolve()
            if not target.is_file():
                errors.append(f"[quick-start-reference-card.html] Broken ref: '{r}'")

    # 4. Verify Markdown links, forbidden phrases, and README Case Study word count
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    md_files = sorted(PROJECT_ROOT.glob("*.md"))
    for md_file in md_files:
        raw = md_file.read_text(encoding="utf-8")
        low = raw.lower()
        for bad in FORBIDDEN:
            if bad in low:
                errors.append(f"[{md_file.name}] Forbidden phrase: '{bad}'")
        if re.search(r"\btbd\b", low):
            errors.append(f"[{md_file.name}] Forbidden placeholder 'TBD'")

        stripped = re.sub(r"```.*?```", "", raw, flags=re.S)
        for match in md_link_re.findall(stripped):
            target = match.strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            part = unquote(target.split("#")[0])
            if part and not (md_file.parent / part).resolve().exists():
                errors.append(f"[{md_file.name}] Broken Markdown link: '{target}'")

    readme_text = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    for h in [
        "### Project Goal & Audience",
        "### Scope & Ownership",
        "### Tools & Workflow",
        "### Key Editorial Decisions",
        "### Deliverable Links",
    ]:
        if h not in readme_text:
            errors.append(f"[README.md] Missing Case Study heading: {h}")

    m = re.search(r"## Case Study\s+(.*?)\n---", readme_text, flags=re.S)
    if not m:
        errors.append("[README.md] Missing '## Case Study' section")
    else:
        words = len(re.sub(r"^###\s+", "", m.group(1), flags=re.M).split())
        print(f"README.md Case Study Header word count: {words} words (150-200)")
        if not (150 <= words <= 200):
            errors.append(f"[README.md] Case Study word count {words} outside 150-200")

    if errors:
        print("\nVERIFICATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nALL SVG, PNG, 2-PAGE PDF, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
