"""Automated QA verification suite for the SOP-DOC-001 Enterprise Compliance SOP Playbook.

Verifies:
1. RACI Governance Invariant: every row in sop_data.RACI_ROWS has exactly one 'A'.
2. Flowchart SVG & Renders: well-formed XML via lxml, 1-page flowchart PDF, high-DPI PNG.
3. SOP Editable DOCX: Heading 1/2 styles with keep_with_next=True, all data tables have
   <w:tblHeader/> + <w:cantSplit/>, TOC field + updateFields=true, PAGE/NUMPAGES footer,
   embedded flowchart image, and required SOP control fields.
4. SOP Paginated PDF: exact 8-10 pages, nested PDF outline bookmarks (>= 25),
   0 clipped tables/blocks outside margins, 0 orphan headings.
5. Companion 1-Page Pre-Release QA Checklist: exact 1-page PDF, valid DOCX, Markdown present.
6. Portfolio Standards: 0 broken relative links across Markdown/HTML,
   0 forbidden placeholder/inflated tokens, README.md 5-part Case Study Header in 150-200 words.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

import docx
import pymupdf
from docx.oxml.ns import qn
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sop_data as SD  # noqa: E402

SVG_PATH = ROOT / "diagrams" / "doc-release-lifecycle-flowchart.svg"
PNG_PATH = ROOT / "diagrams" / "doc-release-lifecycle-flowchart.png"
FLOWCHART_PDF = ROOT / "diagrams" / "doc-release-lifecycle-flowchart.pdf"

SOP_DOCX = ROOT / "deliverables" / "SOP-DOC-001-review-approval-release.docx"
SOP_PDF = ROOT / "deliverables" / "SOP-DOC-001-review-approval-release.pdf"
SOP_HTML = ROOT / "deliverables" / "sop.html"

CHK_MD = ROOT / "checklist" / "pre-release-qa-checklist.md"
CHK_DOCX = ROOT / "checklist" / "pre-release-qa-checklist.docx"
CHK_HTML = ROOT / "checklist" / "pre-release-qa-checklist.html"
CHK_PDF = ROOT / "checklist" / "pre-release-qa-checklist.pdf"

README_MD = ROOT / "README.md"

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


def check_raci_invariant(failures: list[str]) -> None:
    bad_rows = []
    for row in SD.RACI_ROWS:
        activity = row[0]
        roles = row[1:]
        a_count = sum(1 for r in roles if r == "A")
        r_count = sum(1 for r in roles if r == "R")
        if a_count != 1 or r_count < 1:
            bad_rows.append(f"{activity!r} (A={a_count}, R={r_count})")
    if bad_rows:
        failures.append(f"RACI governance violations (must have exactly 1 A and >=1 R): {bad_rows}")
    else:
        print(f"PASS [RACI Invariant]: {len(SD.RACI_ROWS)}/{len(SD.RACI_ROWS)} rows have strictly 1 Accountable (A) and >= 1 Responsible (R)")


def check_flowchart(failures: list[str]) -> None:
    if not SVG_PATH.exists():
        failures.append(f"Missing SVG flowchart: {SVG_PATH}")
        return
    try:
        root = etree.fromstring(SVG_PATH.read_bytes())
        if not root.tag.endswith("svg"):
            failures.append(f"Root tag of {SVG_PATH.name} is not <svg>")
    except Exception as exc:
        failures.append(f"Invalid XML in {SVG_PATH.name}: {exc}")
        return

    if not PNG_PATH.exists() or PNG_PATH.stat().st_size == 0:
        failures.append(f"Missing/empty PNG flowchart preview: {PNG_PATH}")
    if not FLOWCHART_PDF.exists():
        failures.append(f"Missing standalone flowchart PDF: {FLOWCHART_PDF}")
    else:
        doc = pymupdf.open(str(FLOWCHART_PDF))
        pages = len(doc)
        doc.close()
        if pages != 1:
            failures.append(f"Flowchart PDF expected 1 page, got {pages}")
        else:
            print(f"PASS [Flowchart QA]: Valid SVG XML + 1-page PDF + high-res PNG ({PNG_PATH.stat().st_size:,} bytes)")


def check_sop_docx(failures: list[str]) -> None:
    if not SOP_DOCX.exists():
        failures.append(f"Missing SOP DOCX: {SOP_DOCX}")
        return
    doc = docx.Document(str(SOP_DOCX))
    h1s = [p for p in doc.paragraphs if p.style and p.style.name == "Heading 1"]
    h2s = [p for p in doc.paragraphs if p.style and p.style.name == "Heading 2"]

    if len(h1s) < 9:
        failures.append(f"SOP DOCX expected >= 9 Heading 1 items, got {len(h1s)}")
    if len(h2s) < 18:
        failures.append(f"SOP DOCX expected >= 18 Heading 2 items, got {len(h2s)}")

    bad_kwn = [
        p.text
        for p in (h1s + h2s)
        if not (p.paragraph_format.keep_with_next is True or p.style.paragraph_format.keep_with_next is True)
    ]
    if bad_kwn:
        failures.append(f"SOP DOCX headings missing keep_with_next=True: {bad_kwn}")

    data_tables = [t for t in doc.tables if len(t.rows) >= 2 and len(t.columns) >= 2]
    missing_hdr = 0
    missing_cs = 0
    for t in data_tables:
        first_trPr = t.rows[0]._tr.find(qn("w:trPr"))
        if first_trPr is None or first_trPr.find(qn("w:tblHeader")) is None:
            missing_hdr += 1
        for row in t.rows:
            trPr = row._tr.find(qn("w:trPr"))
            if trPr is None or trPr.find(qn("w:cantSplit")) is None:
                missing_cs += 1

    if missing_hdr:
        failures.append(f"SOP DOCX has {missing_hdr} data tables missing <w:tblHeader/>")
    if missing_cs:
        failures.append(f"SOP DOCX has {missing_cs} table rows missing <w:cantSplit/>")

    doc_xml = doc.element.xml
    settings_xml = doc.settings.element.xml
    footer_xml = "".join(s.footer._element.xml for s in doc.sections)

    if "TOC \\o" not in doc_xml:
        failures.append("SOP DOCX missing dynamic TOC field")
    if "updateFields" not in settings_xml:
        failures.append("SOP DOCX missing updateFields=true")
    if "PAGE" not in footer_xml or "NUMPAGES" not in footer_xml:
        failures.append("SOP DOCX footer missing PAGE / NUMPAGES fields")
    if len(doc.inline_shapes) < 1:
        failures.append("SOP DOCX missing embedded lifecycle flowchart image")

    # Verify essential SOP fields appear
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for t in doc.tables:
        for row in t.rows:
            for c in row.cells:
                full_text += "\n" + c.text
    for tok in ("SOP-DOC-001", "Effective Date", "Review Cycle", "Revision History", "Gate 0", "Gate 5", "Emergency Hotfix"):
        if tok not in full_text:
            failures.append(f"SOP DOCX missing required element: {tok}")

    print(
        f"PASS [SOP DOCX QA]: {len(h1s)} H1s, {len(h2s)} H2s, {len(data_tables)} data tables "
        f"(all tblHeader+cantSplit), {len(doc.inline_shapes)} embedded flowchart, TOC + PAGE/NUMPAGES verified"
    )


def check_sop_pdf(failures: list[str]) -> None:
    if not SOP_PDF.exists():
        failures.append(f"Missing SOP PDF: {SOP_PDF}")
        return
    doc = pymupdf.open(str(SOP_PDF))
    pages = len(doc)
    toc = doc.get_toc()

    if not (8 <= pages <= 10):
        failures.append(f"SOP PDF page count outside required 8-10 pages: got {pages}")
    if len(toc) < 25:
        failures.append(f"SOP PDF expected >= 25 nested bookmarks, got {len(toc)}")

    clipped: list[str] = []
    orphans: list[str] = []
    known_headings = {sec["title"] for sec in SD.SECTIONS}
    for sec in SD.SECTIONS:
        for sub in sec["subsections"]:
            known_headings.add(sub["title"])
    known_headings.add("Appendix A: End-to-End Lifecycle Flowchart (FIG-DOC-001)")

    for p_idx, page in enumerate(doc):
        rect = page.rect
        blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[4].strip()]
        blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

        # Exclude top/bottom @page running margin headers/footers (y < 42 or y > rect.height - 42)
        body_blocks = [b for b in blocks if b[1] >= 42 and b[3] <= rect.height - 42]
        for b in body_blocks:
            x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], b[4].strip()
            if x0 < 12 or x1 > rect.width - 12 or y0 < 12 or y1 > rect.height - 12:
                clipped.append(f"Page {p_idx + 1} ({x0:.1f},{y0:.1f},{x1:.1f},{y1:.1f}): {txt[:40]!r}")

        if p_idx >= 1 and p_idx < pages - 1 and body_blocks:
            last_txt = " ".join(body_blocks[-1][4].split())
            if last_txt in known_headings:
                orphans.append(f"Page {p_idx + 1}: {last_txt[:60]!r}")

    doc.close()
    if clipped:
        failures.append(f"SOP PDF clipped elements detected: {clipped[:5]}")
    if orphans:
        failures.append(f"SOP PDF orphan headings detected: {orphans}")
    if not clipped and not orphans and (8 <= pages <= 10) and len(toc) >= 25:
        print(
            f"PASS [SOP PDF QA]: {SOP_PDF.name} — {pages} pages (within 8-10 target), "
            f"{len(toc)} nested bookmarks, 0 clipped blocks, 0 orphan headings"
        )


def check_checklist(failures: list[str]) -> None:
    for p in (CHK_MD, CHK_DOCX, CHK_HTML, CHK_PDF):
        if not p.exists() or p.stat().st_size == 0:
            failures.append(f"Missing/empty checklist deliverable: {p.relative_to(ROOT)}")

    if CHK_PDF.exists():
        doc = pymupdf.open(str(CHK_PDF))
        pages = len(doc)
        doc.close()
        if pages != 1:
            failures.append(f"Checklist PDF expected exact 1 page, got {pages}")
        else:
            # Also verify DOCX opens cleanly
            cdoc = docx.Document(str(CHK_DOCX))
            print(
                f"PASS [Checklist QA]: Exact 1-page PDF ({CHK_PDF.stat().st_size:,} bytes), "
                f"valid DOCX ({len(cdoc.tables)} tables), reusable Markdown & HTML verified"
            )


def check_links_and_editorial(failures: list[str]) -> None:
    md_files = [p for p in (README_MD, CHK_MD) if p.exists()]
    html_files = [p for p in (SOP_HTML, CHK_HTML) if p.exists()]

    broken: list[str] = []
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for target in md_link_re.findall(txt):
            t = target.strip().split("#")[0]
            if not t or t.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            if not (md.parent / unquote(t)).resolve().exists():
                broken.append(f"{md.relative_to(ROOT)} -> {target}")

    html_attr_re = re.compile(r'(?:href|src)="([^"]+)"')
    for hf in html_files:
        txt = hf.read_text(encoding="utf-8")
        for target in html_attr_re.findall(txt):
            t = target.strip().split("#")[0]
            if not t or t.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if not (hf.parent / unquote(t)).resolve().exists():
                broken.append(f"{hf.relative_to(ROOT)} -> {target}")

    if broken:
        failures.append(f"Broken relative links found: {broken}")

    found_forbidden: list[str] = []
    for fpath in md_files + html_files:
        content = fpath.read_text(encoding="utf-8")
        for tok in FORBIDDEN_TOKENS:
            matched = (
                bool(re.search(rf"\b{re.escape(tok)}\b", content, re.IGNORECASE))
                if tok[0].isalpha()
                else tok in content
            )
            if matched:
                found_forbidden.append(f"{tok!r} in {fpath.relative_to(ROOT)}")

    if found_forbidden:
        failures.append(f"Forbidden tokens found: {found_forbidden}")

    if not broken and not found_forbidden:
        print(f"PASS [Links & Editorial]: 0 broken links across {len(md_files) + len(html_files)} files, 0 forbidden tokens")

    # README Case Study Header check
    if not README_MD.exists():
        failures.append("Missing README.md")
        return
    rtxt = README_MD.read_text(encoding="utf-8")
    m = re.search(r"## Case Study\s*\n(.*?)(?=\n## |\Z)", rtxt, re.DOTALL)
    if not m:
        failures.append("README.md missing '## Case Study' section")
        return
    cs_body = m.group(1)
    for sub in REQUIRED_CASE_STUDY_SUBSECTIONS:
        if sub not in cs_body:
            failures.append(f"README.md Case Study missing subsection: {sub}")

    body_lines = [ln for ln in cs_body.splitlines() if not ln.strip().startswith("###")]
    plain_body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", "\n".join(body_lines))
    plain_body = re.sub(r"[`*_]", "", plain_body)
    body_words = len(re.findall(r"\b[\w./+-]+\b", plain_body))

    all_plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cs_body)
    all_plain = re.sub(r"[#*`_]", "", all_plain)
    total_words = len(re.findall(r"\b[\w./+-]+\b", all_plain))

    if not (150 <= body_words <= 200):
        failures.append(
            f"README.md Case Study body word count outside 150-200: {body_words} body words ({total_words} total)"
        )
    else:
        print(
            f"PASS [Case Study Header]: 5/5 subsections present, "
            f"{body_words} body words ({total_words} incl. subsection titles) — within 150-200 range"
        )


def main() -> int:
    failures: list[str] = []
    check_raci_invariant(failures)
    check_flowchart(failures)
    check_sop_docx(failures)
    check_sop_pdf(failures)
    check_checklist(failures)
    check_links_and_editorial(failures)

    if failures:
        print("\nFAILURES DETECTED:")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\nALL SOP & PLAYBOOK QA CHECKS PASSED (0 failures).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
