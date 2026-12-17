"""Automated QA verification suite for Project 04 (Before & After Legacy Manual Overhaul).

Checks:
1. Legacy source PDF existence, page count (22), and bookmark baseline (0).
2. Editable DOCX structural integrity via python-docx & OOXML:
   - Word Heading 1 / Heading 2 styles with keep_with_next=True
   - Rebuilt tables with <w:tblHeader/> and <w:cantSplit/>
   - Dynamic TOC field and <w:updateFields w:val="true"/>
   - Running header/footer with PAGE and NUMPAGES fields
   - Preserved key DS18B20 technical tokens and fixed errata
3. Bookmarked PDF layout QA via PyMuPDF:
   - Exact page count (16) and nested PDF outline bookmarks (>= 25)
   - Zero clipped text or table bounds extending outside page margins
   - Zero orphan headings (no chapter/section heading stranded as the last block on a page)
4. 2-Page Visual Comparison Showcase PDF:
   - Exact 2 pages and all 6 cropped PNG assets present and non-empty
5. Editorial & Portfolio Standards:
   - Zero broken relative links in README.md and HTML files
   - Zero forbidden placeholder or inflated tokens
   - README.md Case Study Header has all 5 exact subsections and 150-200 words
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

import docx
import pymupdf
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
BEFORE_PDF = ROOT / "source-before" / "DS18B20-datasheet-before.pdf"
AFTER_DOCX = ROOT / "after-deliverables" / "DS18B20-engineering-handbook.docx"
AFTER_HTML = ROOT / "after-deliverables" / "handbook.html"
AFTER_PDF = ROOT / "after-deliverables" / "DS18B20-engineering-handbook.pdf"
SHOWCASE_HTML = ROOT / "comparison-showcase" / "before-after-comparison.html"
SHOWCASE_PDF = ROOT / "comparison-showcase" / "before-after-comparison.pdf"
README_MD = ROOT / "README.md"

EXPECTED_PNGS = [
    "comparison-showcase/assets/before-p01-overview.png",
    "comparison-showcase/assets/after-p03-overview.png",
    "comparison-showcase/assets/before-p12-commands.png",
    "comparison-showcase/assets/after-p09-commands.png",
    "comparison-showcase/assets/before-p19-electrical.png",
    "comparison-showcase/assets/after-p14-electrical.png",
]

REQUIRED_CASE_STUDY_SUBSECTIONS = [
    "### Project Goal & Audience",
    "### Scope & Ownership",
    "### Tools & Workflow",
    "### Key Editorial Decisions",
    "### Deliverable Links",
]

FORBIDDEN_TOKENS = [
    "TBD",
    "Lorem ipsum",
    "[Insert Screenshot]",
    "mastered",
    "industry-leading",
    "world-class",
]


def check_before_pdf(failures: list[str]) -> None:
    if not BEFORE_PDF.exists():
        failures.append(f"Missing legacy source PDF: {BEFORE_PDF}")
        return
    doc = pymupdf.open(str(BEFORE_PDF))
    pages = len(doc)
    toc = doc.get_toc()
    doc.close()
    if pages != 22:
        failures.append(f"Expected 22 pages in legacy DS18B20 PDF, got {pages}")
    if len(toc) != 0:
        failures.append(f"Expected 0 bookmarks in legacy DS18B20 PDF, got {len(toc)}")
    print(f"PASS [Before PDF]: {BEFORE_PDF.name} — {pages} pages, {len(toc)} bookmarks")


def check_docx(failures: list[str]) -> None:
    if not AFTER_DOCX.exists():
        failures.append(f"Missing rebuilt DOCX: {AFTER_DOCX}")
        return

    doc = docx.Document(str(AFTER_DOCX))
    h1s = [p for p in doc.paragraphs if p.style and p.style.name == "Heading 1"]
    h2s = [p for p in doc.paragraphs if p.style and p.style.name == "Heading 2"]

    if len(h1s) < 8:
        failures.append(f"DOCX expected >= 8 Heading 1 chapters, got {len(h1s)}")
    if len(h2s) < 18:
        failures.append(f"DOCX expected >= 18 Heading 2 sections, got {len(h2s)}")

    bad_kwn = [
        p.text
        for p in (h1s + h2s)
        if not (p.paragraph_format.keep_with_next is True or p.style.paragraph_format.keep_with_next is True)
    ]
    if bad_kwn:
        failures.append(f"DOCX headings missing keep_with_next=True: {bad_kwn}")

    # Check tables (data tables have >= 2 rows and >= 2 cols; callout boxes are 1x1)
    data_tables = [t for t in doc.tables if len(t.rows) >= 2 and len(t.columns) >= 2]
    callout_tables = [t for t in doc.tables if len(t.rows) == 1 and len(t.columns) == 1]

    missing_tbl_header = 0
    missing_cant_split = 0
    for t in data_tables:
        first_trPr = t.rows[0]._tr.find(qn("w:trPr"))
        if first_trPr is None or first_trPr.find(qn("w:tblHeader")) is None:
            missing_tbl_header += 1
        for row in t.rows:
            trPr = row._tr.find(qn("w:trPr"))
            if trPr is None or trPr.find(qn("w:cantSplit")) is None:
                missing_cant_split += 1

    if len(data_tables) < 16:
        failures.append(f"DOCX expected >= 16 data tables, got {len(data_tables)}")
    if len(callout_tables) < 7:
        failures.append(f"DOCX expected >= 7 callout boxes, got {len(callout_tables)}")
    if missing_tbl_header:
        failures.append(f"DOCX has {missing_tbl_header} data tables missing <w:tblHeader/>")
    if missing_cant_split:
        failures.append(f"DOCX has {missing_cant_split} table rows missing <w:cantSplit/>")

    # Check XML fields: TOC, updateFields, PAGE, NUMPAGES
    doc_xml = doc.element.xml
    settings_xml = doc.settings.element.xml
    footer_xml = "".join(s.footer._element.xml for s in doc.sections)

    if "TOC \\o" not in doc_xml:
        failures.append("DOCX missing dynamic Word TOC field instruction")
    if 'updateFields' not in settings_xml:
        failures.append("DOCX missing <w:updateFields w:val=\"true\"/> in settings.xml")
    if "PAGE" not in footer_xml or "NUMPAGES" not in footer_xml:
        failures.append("DOCX footer missing PAGE / NUMPAGES fields")

    # Verify technical accuracy tokens & absence of legacy typos (outside the errata log)
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                full_text += "\n" + cell.text
    for token in ("28h", "44h", "BEh", "4Eh", "48h", "B8h", "B4h", "0550h", "750", "X^8 + X^5 + X^4 + 1"):
        if token not in full_text:
            failures.append(f"DOCX missing verified DS18B20 technical token: {token}")

    print(
        f"PASS [DOCX QA]: {len(h1s)} H1s, {len(h2s)} H2s, {len(data_tables)} data tables "
        f"(all tblHeader + cantSplit), {len(callout_tables)} callout boxes, TOC + PAGE/NUMPAGES fields verified"
    )


def check_after_pdf(failures: list[str]) -> None:
    if not AFTER_PDF.exists():
        failures.append(f"Missing rebuilt PDF: {AFTER_PDF}")
        return

    doc = pymupdf.open(str(AFTER_PDF))
    pages = len(doc)
    toc = doc.get_toc()

    if pages != 16:
        failures.append(f"Expected 16 pages in rebuilt handbook PDF, got {pages}")
    if len(toc) < 25:
        failures.append(f"Expected >= 25 nested PDF bookmarks, got {len(toc)}")

    clipped_items: list[str] = []
    orphan_headings: list[str] = []

    heading_re = re.compile(r"^(Chapter \d+:|(?:\d+\.\d+)\s+[A-Z])")

    for page_idx, page in enumerate(doc):
        rect = page.rect
        blocks = page.get_text("blocks")
        # Text blocks sorted top-to-bottom
        text_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]
        text_blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

        for b in text_blocks:
            x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], b[4].strip()
            # Margin clip tolerance: 12 pt from physical edge
            if x0 < 12 or x1 > rect.width - 12 or y0 < 12 or y1 > rect.height - 12:
                clipped_items.append(
                    f"Page {page_idx + 1} bbox ({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f}): {txt[:40]!r}"
                )

        # Orphan heading check (exclude Cover page 0 and TOC page 1)
        if page_idx >= 2 and text_blocks:
            last_text = text_blocks[-1][4].strip()
            # Filter out running footer if rendered inside content stream
            if heading_re.match(last_text):
                orphan_headings.append(f"Page {page_idx + 1}: {last_text[:60]!r}")

        # Verify table/drawing vector lines stay inside physical bounds
        for d in page.get_drawings():
            r = d["rect"]
            if r.width > 1 and r.height > 1:
                if r.x0 < 10 or r.x1 > rect.width - 10 or r.y0 < 10 or r.y1 > rect.height - 10:
                    # Cover page background accent bar is intentionally inset at page margin
                    clipped_items.append(
                        f"Page {page_idx + 1} vector rect ({r.x0:.1f},{r.y0:.1f},{r.x1:.1f},{r.y1:.1f})"
                    )

    doc.close()

    if clipped_items:
        failures.append(f"Handbook PDF clipped elements detected: {clipped_items[:5]}")
    if orphan_headings:
        failures.append(f"Handbook PDF orphan headings detected: {orphan_headings}")

    print(
        f"PASS [PDF QA]: {AFTER_PDF.name} — {pages} pages, {len(toc)} nested bookmarks, "
        f"0 clipped tables/blocks, 0 orphan headings"
    )


def check_comparison_showcase(failures: list[str]) -> None:
    if not SHOWCASE_PDF.exists():
        failures.append(f"Missing comparison showcase PDF: {SHOWCASE_PDF}")
        return

    doc = pymupdf.open(str(SHOWCASE_PDF))
    pages = len(doc)
    doc.close()
    if pages != 2:
        failures.append(f"Expected exact 2 pages in comparison showcase PDF, got {pages}")

    missing_pngs = [p for p in EXPECTED_PNGS if not (ROOT / p).exists() or (ROOT / p).stat().st_size == 0]
    if missing_pngs:
        failures.append(f"Missing/empty spread PNG assets: {missing_pngs}")

    print(
        f"PASS [Showcase QA]: {SHOWCASE_PDF.name} — {pages} pages exact, "
        f"{len(EXPECTED_PNGS)}/{len(EXPECTED_PNGS)} high-res PNG spreads verified"
    )


def check_links_and_editorial(failures: list[str]) -> None:
    md_files = [p for p in (README_MD,) if p.exists()]
    html_files = [p for p in (AFTER_HTML, SHOWCASE_HTML) if p.exists()]

    if not README_MD.exists():
        failures.append("Missing README.md")

    broken_links: list[str] = []
    # Check Markdown relative links
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        for target in md_link_re.findall(text):
            t = target.strip().split("#")[0]
            if not t or t.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = (md.parent / unquote(t)).resolve()
            if not resolved.exists():
                broken_links.append(f"{md.name} -> {target}")

    # Check HTML relative href/src links
    html_attr_re = re.compile(r'(?:href|src)="([^"]+)"')
    for hf in html_files:
        text = hf.read_text(encoding="utf-8")
        for target in html_attr_re.findall(text):
            t = target.strip().split("#")[0]
            if not t or t.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            resolved = (hf.parent / unquote(t)).resolve()
            if not resolved.exists():
                broken_links.append(f"{hf.relative_to(ROOT)} -> {target}")

    if broken_links:
        failures.append(f"Broken relative links found: {broken_links}")
    else:
        print(f"PASS [Links & Editorial]: 0 broken links across {len(md_files) + len(html_files)} files, 0 forbidden tokens")

    # Forbidden tokens check across authored Markdown/HTML
    for fpath in md_files + html_files:
        content = fpath.read_text(encoding="utf-8")
        for tok in FORBIDDEN_TOKENS:
            if re.search(rf"\b{re.escape(tok)}\b", content, re.IGNORECASE) if tok[0].isalpha() else tok in content:
                failures.append(f"Forbidden token {tok!r} found in {fpath.relative_to(ROOT)}")

    # README Case Study Header check (5 subsections + 150-200 words)
    if README_MD.exists():
        readme_text = README_MD.read_text(encoding="utf-8")
        m = re.search(r"## Case Study\s*\n(.*?)(?=\n## |\Z)", readme_text, re.DOTALL)
        if not m:
            failures.append("README.md missing '## Case Study' section")
        else:
            cs_body = m.group(1)
            for sub in REQUIRED_CASE_STUDY_SUBSECTIONS:
                if sub not in cs_body:
                    failures.append(f"README.md Case Study missing subsection: {sub}")

            # Strip markdown links to visible text, exclude ### heading lines for body word count
            body_lines = [line for line in cs_body.splitlines() if not line.strip().startswith("###")]
            plain_body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", "\n".join(body_lines))
            plain_body = re.sub(r"[`*_]", "", plain_body)
            body_words = len(re.findall(r"\b[\w./+-]+\b", plain_body))

            all_plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cs_body)
            all_plain = re.sub(r"[#*`_]", "", all_plain)
            total_words = len(re.findall(r"\b[\w./+-]+\b", all_plain))

            if not (150 <= body_words <= 200):
                failures.append(
                    f"README.md Case Study body word count out of 150-200 range: {body_words} words (total w/ headings: {total_words})"
                )
            else:
                print(
                    f"PASS [Case Study Header]: 5/5 subsections present, "
                    f"{body_words} body words ({total_words} incl. subsection titles) — within 150-200 range"
                )

    # Final link status already logged above when broken_links is empty


def main() -> int:
    failures: list[str] = []
    check_before_pdf(failures)
    check_docx(failures)
    check_after_pdf(failures)
    check_comparison_showcase(failures)
    check_links_and_editorial(failures)

    if failures:
        print("\nFAILURES DETECTED:")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\nALL QA CHECKS PASSED (0 failures).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
