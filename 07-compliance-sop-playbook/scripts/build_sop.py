"""Single-source builder for SOP-DOC-001:
'Technical Documentation Review, Approval, and Release SOP' (v2.0).

Outputs:
1. deliverables/SOP-DOC-001-review-approval-release.docx  (editable python-docx)
2. deliverables/sop.html & deliverables/sop.css           (semantic print HTML5/CSS)
3. deliverables/SOP-DOC-001-review-approval-release.pdf   (8-10 page bookmarked PDF
   with embedded vector SVG flowchart)
"""

from __future__ import annotations

import html
import shutil
import subprocess
import sys
from pathlib import Path

import docx
import pymupdf
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sop_data as SD  # noqa: E402

DELIV_DIR = ROOT / "deliverables"
DOCX_PATH = DELIV_DIR / "SOP-DOC-001-review-approval-release.docx"
HTML_PATH = DELIV_DIR / "sop.html"
CSS_PATH = DELIV_DIR / "sop.css"
PDF_PATH = DELIV_DIR / "SOP-DOC-001-review-approval-release.pdf"
FLOWCHART_SVG = ROOT / "diagrams" / "doc-release-lifecycle-flowchart.svg"
FLOWCHART_PNG = ROOT / "diagrams" / "doc-release-lifecycle-flowchart.png"

# Unified Enterprise Compliance Palette
NAVY_HEX = "0F2942"
BLUE_HEX = "0369A1"
SLATE_HEX = "334155"
MUTED_HEX = "64748B"
BORDER_HEX = "CBD5E1"
ZEBRA_HEX = "F8FAFC"

NAVY_RGB = RGBColor(0x0F, 0x29, 0x42)
BLUE_RGB = RGBColor(0x03, 0x69, 0xA1)
INK_RGB = RGBColor(0x0F, 0x17, 0x2A)
MUTED_RGB = RGBColor(0x47, 0x55, 0x69)

RACI_STYLE = {
    "R": ("E0F2FE", RGBColor(0x03, 0x69, 0xA1)),  # Steel blue
    "A": ("FEE2E2", RGBColor(0x99, 0x1B, 0x1B)),  # Crimson bold
    "C": ("FEF3C7", RGBColor(0x92, 0x40, 0x0E)),  # Amber
    "I": ("F1F5F9", RGBColor(0x47, 0x55, 0x69)),  # Neutral slate
}

CALLOUT_STYLE = {
    "policy": ("F0F9FF", "0369A1", RGBColor(0x0C, 0x4A, 0x6E)),
    "audit": ("F0FDF4", "15803D", RGBColor(0x16, 0x65, 0x34)),
    "escalation": ("FEF2F2", "B91C1C", RGBColor(0x99, 0x1B, 0x1B)),
}


# ---------------------------------------------------------------------------
# OOXML Helper Utilities for python-docx
# ---------------------------------------------------------------------------
def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=75, bottom=75, left=105, right=105) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color=BORDER_HEX, sz="4") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def mark_row_header_and_cant_split(row, is_header: bool = False) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))


def append_field(paragraph, instruction: str, fallback_text: str = "") -> None:
    run_begin = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    if fallback_text:
        r_fb = paragraph.add_run(fallback_text)
        r_fb.font.size = Pt(8.5)
        r_fb.font.color.rgb = MUTED_RGB

    run_end = paragraph.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def enable_update_fields_on_open(doc: docx.Document) -> None:
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)


def add_callout_docx(doc: docx.Document, kind: str, title: str, text: str) -> None:
    fill_hex, border_hex, title_rgb = CALLOUT_STYLE.get(kind, CALLOUT_STYLE["policy"])
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=140)
    mark_row_header_and_cant_split(tbl.rows[0], is_header=False)

    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER_HEX}"/>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f"</w:tcBorders>"
    )
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r_title = p.add_run(title)
    r_title.bold = True
    r_title.font.size = Pt(9.5)
    r_title.font.color.rgb = title_rgb

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.15
    r_body = p2.add_run(text)
    r_body.font.size = Pt(9.2)
    r_body.font.color.rgb = INK_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_styled_table_docx(
    doc: docx.Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float] | None = None,
    is_raci: bool = False,
) -> None:
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(3)
    p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(caption)
    rc.bold = True
    rc.font.size = Pt(9.2)
    rc.font.color.rgb = NAVY_RGB

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    if widths is None:
        if is_raci:
            widths = [2.30, 0.70, 0.70, 0.70, 0.70, 0.70, 0.70]
        else:
            w_each = round(6.5 / len(headers), 2)
            widths = [w_each] * len(headers)

    # Header row
    hdr_row = tbl.rows[0]
    mark_row_header_and_cant_split(hdr_row, is_header=True)
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = Inches(widths[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if is_raci and idx > 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(8.3 if is_raci else 8.8)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        mark_row_header_and_cant_split(row, is_header=False)
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.width = Inches(widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=65, bottom=65, left=80, right=80)

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12

            if is_raci and c_idx > 0 and val in RACI_STYLE:
                fill_hex, txt_rgb = RACI_STYLE[val]
                set_cell_shading(cell, fill_hex)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(val)
                run.bold = True
                run.font.size = Pt(9.0)
                run.font.color.rgb = txt_rgb
            else:
                if r_idx % 2 == 1:
                    set_cell_shading(cell, ZEBRA_HEX)
                run = p.add_run(str(val))
                run.font.size = Pt(8.5 if is_raci else 8.6)
                run.font.color.rgb = INK_RGB
                if c_idx == 0 and not is_raci:
                    run.bold = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


# ---------------------------------------------------------------------------
# 1. Build Editable Word (.docx)
# ---------------------------------------------------------------------------
def build_docx() -> None:
    doc = docx.Document()
    enable_update_fields_on_open(doc)

    # Page Setup (US Letter, 0.85" top/bottom, 1.0" left/right -> 6.5" body width)
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.different_first_page_header_footer = True

    # Configure Base Styles
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.font.color.rgb = INK_RGB
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(5)

    for level, size, color, sb, sa in (
        ("Heading 1", 14.5, NAVY_RGB, 14, 5),
        ("Heading 2", 11.2, BLUE_RGB, 10, 3),
        ("Heading 3", 10.0, INK_RGB, 7, 2),
    ):
        st = doc.styles[level]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.keep_with_next = True

    # Running Header (pages 2+)
    hdr_p = sec.header.paragraphs[0]
    hdr_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_h = hdr_p.add_run(
        f"{SD.DOC_META['doc_id']}  |  {SD.DOC_META['title']}  |  v{SD.DOC_META['version']} ({SD.DOC_META['status']})"
    )
    r_h.font.size = Pt(8.2)
    r_h.font.color.rgb = MUTED_RGB

    # Running Footer (pages 2+) with live PAGE and NUMPAGES fields
    ftr_p = sec.footer.paragraphs[0]
    ftr_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rf1 = ftr_p.add_run(
        f"Controlled Document — Effective {SD.DOC_META['effective_date']}  |  Page "
    )
    rf1.font.size = Pt(8.2)
    rf1.font.color.rgb = MUTED_RGB
    append_field(ftr_p, "PAGE", "1")
    rf2 = ftr_p.add_run(" of ")
    rf2.font.size = Pt(8.2)
    rf2.font.color.rgb = MUTED_RGB
    append_field(ftr_p, "NUMPAGES", "9")

    # ---- PAGE 1: CONTROLLED COVER BANNER + DOCUMENT CONTROL BLOCK + TOC ----
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner.autofit = False
    bcell = banner.cell(0, 0)
    bcell.width = Inches(6.5)
    set_cell_shading(bcell, NAVY_HEX)
    set_cell_margins(bcell, top=160, bottom=160, left=180, right=180)
    mark_row_header_and_cant_split(banner.rows[0])

    bp1 = bcell.paragraphs[0]
    bp1.paragraph_format.space_after = Pt(3)
    br1 = bp1.add_run("STANDARD OPERATING PROCEDURE  ·  ENTERPRISE QUALITY & DOCUMENTATION GOVERNANCE")
    br1.bold = True
    br1.font.size = Pt(8.5)
    br1.font.color.rgb = RGBColor(0xBA, 0xE6, 0xFD)

    bp2 = bcell.add_paragraph()
    bp2.paragraph_format.space_before = Pt(0)
    bp2.paragraph_format.space_after = Pt(4)
    br2 = bp2.add_run(SD.DOC_META["title"])
    br2.bold = True
    br2.font.size = Pt(18)
    br2.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    bp3 = bcell.add_paragraph()
    bp3.paragraph_format.space_before = Pt(0)
    bp3.paragraph_format.space_after = Pt(0)
    br3 = bp3.add_run(SD.DOC_META["subtitle"])
    br3.font.size = Pt(10)
    br3.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)

    # Document Control Block Table
    p_dc = doc.add_paragraph()
    p_dc.paragraph_format.keep_with_next = True
    p_dc.paragraph_format.space_after = Pt(3)
    rdc = p_dc.add_run("Document Control Block")
    rdc.bold = True
    rdc.font.size = Pt(10.5)
    rdc.font.color.rgb = NAVY_RGB

    dc_tbl = doc.add_table(rows=len(SD.DOC_CONTROL_ROWS), cols=4)
    dc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    dc_tbl.autofit = False
    set_table_borders(dc_tbl)
    dc_widths = [1.35, 1.90, 1.35, 1.90]
    for r_i, (k1, v1, k2, v2) in enumerate(SD.DOC_CONTROL_ROWS):
        row = dc_tbl.rows[r_i]
        mark_row_header_and_cant_split(row, is_header=(r_i == 0))
        vals = [k1, v1, k2, v2]
        for c_i, txt in enumerate(vals):
            cell = row.cells[c_i]
            cell.width = Inches(dc_widths[c_i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=70, bottom=70, left=85, right=85)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(txt)
            run.font.size = Pt(8.8)
            if c_i in (0, 2):
                set_cell_shading(cell, "E0F2FE")
                run.bold = True
                run.font.color.rgb = NAVY_RGB
            else:
                run.font.color.rgb = INK_RGB

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(4)

    add_callout_docx(
        doc,
        "audit",
        "CONTROLLED DOCUMENT NOTICE",
        (
            "Verify that this SOP version matches the active Controlled Document Register before "
            "executing any release workflow. Uncontrolled printed copies are valid on the date of "
            "printing only. Companion Pre-Release QA Checklist: CHK-DOC-001."
        ),
    )

    # Dynamic Word Table of Contents Field
    p_toc_h = doc.add_paragraph("Table of Contents", style="Heading 1")
    p_toc_h.paragraph_format.keep_with_next = True
    p_toc = doc.add_paragraph()
    append_field(
        p_toc,
        'TOC \\o "1-2" \\h \\z \\u',
        "Right-click and select Update Field in Microsoft Word to populate live page numbers.",
    )
    doc.add_page_break()

    # ---- SECTIONS 1 THROUGH 8 ----
    for sec_obj in SD.SECTIONS:
        h1 = doc.add_paragraph(sec_obj["title"], style="Heading 1")
        h1.paragraph_format.keep_with_next = True

        for sub in sec_obj["subsections"]:
            h2 = doc.add_paragraph(sub["title"], style="Heading 2")
            h2.paragraph_format.keep_with_next = True

            for blk in sub["blocks"]:
                btype = blk["type"]
                if btype == "p":
                    p = doc.add_paragraph(blk["text"])
                    p.paragraph_format.space_after = Pt(5)
                elif btype == "bullets":
                    for item in blk["items"]:
                        p = doc.add_paragraph(style="List Bullet")
                        p.paragraph_format.space_after = Pt(3)
                        if ": " in item:
                            lead, rest = item.split(": ", 1)
                            r1 = p.add_run(lead + ": ")
                            r1.bold = True
                            p.add_run(rest)
                        else:
                            p.add_run(item)
                elif btype == "steps":
                    for idx, step in enumerate(blk["items"], start=1):
                        p = doc.add_paragraph()
                        p.paragraph_format.left_indent = Inches(0.25)
                        p.paragraph_format.first_line_indent = Inches(-0.25)
                        p.paragraph_format.space_after = Pt(3)
                        rn = p.add_run(f"{idx}. ")
                        rn.bold = True
                        rn.font.color.rgb = BLUE_RGB
                        p.add_run(step)
                elif btype == "callout":
                    add_callout_docx(doc, blk["kind"], blk["title"], blk["text"])
                elif btype == "table":
                    add_styled_table_docx(
                        doc,
                        blk["caption"],
                        blk["headers"],
                        blk["rows"],
                        widths=blk.get("widths"),
                    )
                elif btype == "raci":
                    add_styled_table_docx(
                        doc,
                        blk["caption"],
                        blk["headers"],
                        blk["rows"],
                        is_raci=True,
                    )

    # ---- APPENDIX A: EMBEDDED 1-PAGE PROCESS FLOWCHART ----
    doc.add_page_break()
    h_app = doc.add_paragraph("Appendix A: End-to-End Lifecycle Flowchart (FIG-DOC-001)", style="Heading 1")
    h_app.paragraph_format.keep_with_next = True
    p_app = doc.add_paragraph(
        "Figure 1 summarizes Gates 0 through 5, role swimlanes, defect rework loops, and the "
        "Emergency Hotfix fast-track. Vector source: diagrams/doc-release-lifecycle-flowchart.svg. "
        "Companion 1-page verification tool: checklist/pre-release-qa-checklist.pdf (CHK-DOC-001)."
    )
    p_app.paragraph_format.space_after = Pt(6)
    p_app.paragraph_format.keep_with_next = True

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(FLOWCHART_PNG), width=Inches(6.2))

    DELIV_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(str(DOCX_PATH))
    print(f"PASS: Built editable SOP DOCX {DOCX_PATH.relative_to(ROOT)} ({DOCX_PATH.stat().st_size:,} bytes)")


# ---------------------------------------------------------------------------
# 2. Build Single-Sourced HTML5/CSS & Cleanly Paginated Bookmarked PDF (8-10 pp.)
# ---------------------------------------------------------------------------
def build_html_css() -> None:
    css = f"""/* ==========================================================================
   SOP-DOC-001 Print & Screen Stylesheet — Enterprise Controlled SOP (US Letter)
   ========================================================================== */

:root {{
  --navy: #0f2942;
  --blue: #0369a1;
  --ink: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --subtle: #f8fafc;
  --font-sans: "Segoe UI", "Inter", system-ui, -apple-system, Roboto, Arial, sans-serif;
  --font-mono: Consolas, "Cascadia Code", ui-monospace, monospace;
}}

*, *::before, *::after {{ box-sizing: border-box; }}

@page {{
  size: letter portrait;
  margin: 0.66in 0.68in 0.66in 0.68in;
  @top-left {{
    content: "SOP-DOC-001 · Technical Documentation Review, Approval, and Release SOP";
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #475569;
    border-bottom: 0.6pt solid #cbd5e1;
    padding-bottom: 4pt;
    margin-bottom: 8pt;
  }}
  @top-right {{
    content: "v2.0 · EFFECTIVE";
    font-family: Consolas, monospace;
    font-size: 7.5pt;
    font-weight: 700;
    color: #0369a1;
    border-bottom: 0.6pt solid #cbd5e1;
    padding-bottom: 4pt;
    margin-bottom: 8pt;
  }}
  @bottom-left {{
    content: "Controlled Document — Effective {SD.DOC_META['effective_date']} · Verify Current Version Before Use";
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.3pt;
    color: #64748b;
    border-top: 0.6pt solid #cbd5e1;
    padding-top: 4pt;
  }}
  @bottom-right {{
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    font-weight: 700;
    color: #0f2942;
    border-top: 0.6pt solid #cbd5e1;
    padding-top: 4pt;
  }}
}}

@page :first {{
  @top-left {{ content: none; border: none; }}
  @top-right {{ content: none; border: none; }}
}}

html, body {{
  margin: 0;
  padding: 0;
  font-family: var(--font-sans);
  font-size: 9pt;
  line-height: 1.38;
  color: var(--ink);
  background: #ffffff;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}}

.cover-banner {{
  background: var(--navy);
  color: #ffffff;
  padding: 18pt 20pt;
  border-radius: 7px;
  margin-bottom: 12pt;
}}

.cover-kicker {{
  font-size: 8pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #bae6fd;
  text-transform: uppercase;
  margin-bottom: 5pt;
}}

.cover-banner h1 {{
  margin: 0 0 5pt 0;
  font-size: 18pt;
  line-height: 1.2;
  font-weight: 800;
  color: #ffffff;
  border: none;
  padding: 0;
}}

.cover-sub {{
  margin: 0;
  font-size: 9.8pt;
  color: #e2e8f0;
}}

.section-label {{
  font-size: 10pt;
  font-weight: 800;
  color: var(--navy);
  margin: 10pt 0 4pt 0;
  break-after: avoid;
}}

h1.chapter-title {{
  font-size: 13pt;
  font-weight: 800;
  color: var(--navy);
  margin: 11pt 0 5pt 0;
  padding-bottom: 2.5pt;
  border-bottom: 1.8pt solid var(--blue);
  break-after: avoid;
  page-break-after: avoid;
}}

h2.subsection-title {{
  font-size: 10.2pt;
  font-weight: 700;
  color: var(--blue);
  margin: 8.5pt 0 3.5pt 0;
  break-after: avoid;
  page-break-after: avoid;
}}

p {{
  margin: 0 0 4.5pt 0;
  orphans: 3;
  widows: 3;
}}

ul, ol {{
  margin: 0 0 5pt 0;
  padding-left: 16pt;
}}

li {{
  margin-bottom: 2.5pt;
}}

code {{
  font-family: var(--font-mono);
  font-size: 8.3pt;
  background: #f1f5f9;
  padding: 0.5pt 3pt;
  border-radius: 3px;
  color: var(--navy);
}}

/* Tables */
.table-caption {{
  font-size: 8.8pt;
  font-weight: 700;
  color: var(--navy);
  margin: 7pt 0 3pt 0;
  break-after: avoid;
  page-break-after: avoid;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 8pt;
  font-size: 8.2pt;
  line-height: 1.32;
}}

thead {{
  display: table-header-group;
}}

tr {{
  break-inside: avoid;
  page-break-inside: avoid;
}}

th, td {{
  border: 0.7pt solid var(--border);
  padding: 3.8pt 5.5pt;
  text-align: left;
  vertical-align: top;
}}

td.nowrap, th.nowrap {{
  white-space: nowrap;
}}

thead th {{
  background: var(--navy);
  color: #ffffff;
  font-weight: 700;
  font-size: 8pt;
}}

tbody tr:nth-child(even) {{
  background: var(--subtle);
}}

table.doc-control td.dc-key {{
  background: #e0f2fe;
  color: var(--navy);
  font-weight: 700;
  width: 18%;
}}

table.doc-control td.dc-val {{
  background: #ffffff;
  width: 32%;
}}

/* RACI Cells */
table.raci th:not(:first-child),
table.raci td:not(:first-child) {{
  text-align: center;
  width: 10.5%;
}}

td.raci-R {{ background: #e0f2fe !important; color: #0369a1; font-weight: 800; }}
td.raci-A {{ background: #fee2e2 !important; color: #991b1b; font-weight: 800; }}
td.raci-C {{ background: #fef3c7 !important; color: #92400e; font-weight: 800; }}
td.raci-I {{ background: #f1f5f9 !important; color: #475569; font-weight: 700; }}

/* Callouts */
.callout {{
  border: 0.8pt solid var(--border);
  border-left-width: 3.5pt;
  border-radius: 4px;
  padding: 7pt 9pt;
  margin: 7pt 0 8pt 0;
  break-inside: avoid;
  page-break-inside: avoid;
}}

.callout-policy {{ background: #f0f9ff; border-left-color: #0369a1; }}
.callout-audit {{ background: #f0fdf4; border-left-color: #15803d; }}
.callout-escalation {{ background: #fef2f2; border-left-color: #b91c1c; }}

.callout-title {{
  font-size: 8.6pt;
  font-weight: 800;
  margin-bottom: 2.5pt;
}}

.callout-policy .callout-title {{ color: #0c4a6e; }}
.callout-audit .callout-title {{ color: #166534; }}
.callout-escalation .callout-title {{ color: #991b1b; }}

.callout p {{ margin: 0; font-size: 8.5pt; }}

/* TOC Card on Page 1 */
.toc-box {{
  border: 0.8pt solid var(--border);
  border-radius: 5px;
  padding: 9pt 12pt;
  background: #f8fafc;
  margin-top: 8pt;
}}

.toc-box h2 {{
  margin: 0 0 6pt 0;
  font-size: 10.5pt;
  color: var(--navy);
  border-bottom: 1pt solid var(--border);
  padding-bottom: 3pt;
}}

.toc-list {{
  list-style: none;
  padding: 0;
  margin: 0;
  columns: 2;
  column-gap: 18pt;
  font-size: 8.4pt;
}}

.toc-list li {{
  margin-bottom: 3.5pt;
  break-inside: avoid;
}}

.toc-list a {{
  color: var(--navy);
  text-decoration: none;
  font-weight: 600;
}}

.toc-list a:hover {{
  text-decoration: underline;
}}

.page-break {{
  break-before: page;
  page-break-before: always;
}}

/* Appendix A Full-Page Flowchart */
.appendix-page {{
  break-before: page;
  page-break-before: always;
}}

.flowchart-frame {{
  border: 0.8pt solid var(--border);
  border-radius: 5px;
  padding: 6pt;
  background: #ffffff;
  text-align: center;
}}

.flowchart-frame img {{
  display: block;
  margin: 0 auto;
  width: 100%;
  max-height: 8.15in;
  object-fit: contain;
}}

.doc-toolbar {{
  display: none;
}}

.table-scroll {{
  width: 100%;
}}

@media screen {{
  body {{
    background: #e2e8f0;
    padding: 18px 16px 32px;
  }}
  .doc-toolbar {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px 14px;
    max-width: 8.5in;
    margin: 0 auto 14px;
    padding: 12px 16px;
    background: #0f172a;
    color: #f8fafc;
    border-radius: 8px;
    box-shadow: 0 6px 18px rgb(15 23 42 / 0.16);
  }}
  .doc-toolbar-meta {{
    display: flex;
    flex-direction: column;
    gap: 2px;
  }}
  .doc-toolbar-title {{
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
  }}
  .doc-toolbar-sub {{
    font-size: 11.5px;
    color: #94a3b8;
  }}
  .doc-toolbar-actions {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .toolbar-btn {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 7px 11px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    border: 1px solid #334155;
    background: #1e293b;
    color: #f1f5f9;
  }}
  .toolbar-btn:hover {{
    background: #334155;
    border-color: #64748b;
  }}
  .toolbar-btn-primary {{
    background: #0284c7;
    border-color: #0284c7;
    color: #ffffff;
  }}
  .toolbar-btn-primary:hover {{
    background: #0369a1;
    border-color: #0369a1;
  }}
  .table-scroll {{
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }}
  main.document {{
    max-width: 8.5in;
    margin: 0 auto;
    background: #ffffff;
    padding: 0.72in;
    box-shadow: 0 8px 28px rgb(15 23 42 / 0.14);
  }}
}}

@media screen and (max-width: 780px) {{
  body {{
    padding: 10px 8px 20px;
    font-size: 13px;
  }}
  .doc-toolbar {{
    padding: 12px;
  }}
  .doc-toolbar-actions {{
    width: 100%;
  }}
  .toolbar-btn {{
    flex: 1 1 auto;
    font-size: 11.5px;
    padding: 8px 10px;
  }}
  main.document {{
    padding: 16px 14px;
  }}
  .cover-banner {{
    padding: 14px 16px;
  }}
  .cover-banner h1 {{
    font-size: 19px;
  }}
  .toc-list {{
    columns: 1;
    font-size: 12.5px;
  }}
  table {{
    min-width: 520px;
    font-size: 11.5px;
  }}
  table.doc-control {{
    min-width: 460px;
  }}
  .flowchart-frame img {{
    max-height: none;
  }}
}}

@media print {{
  .doc-toolbar {{
    display: none !important;
  }}
  .table-scroll {{
    overflow: visible;
  }}
}}
"""
    CSS_PATH.write_text(css, encoding="utf-8")

    parts: list[str] = []
    parts.append(
        f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(SD.DOC_META['doc_id'])} — {html.escape(SD.DOC_META['title'])}</title>
  <link rel="stylesheet" href="./sop.css">
</head>
<body>
<nav class="doc-toolbar" aria-label="SOP Playbook Deliverables">
  <div class="doc-toolbar-meta">
    <span class="doc-toolbar-title">SOP-DOC-001 Compliance Playbook — Full Deliverables</span>
    <span class="doc-toolbar-sub">Open or download the 10-page bookmarked PDF, editable Word SOP, lifecycle flowchart, or 1-page QA checklist</span>
  </div>
  <div class="doc-toolbar-actions">
    <a class="toolbar-btn toolbar-btn-primary" href="./SOP-DOC-001-review-approval-release.pdf" target="_blank" rel="noopener noreferrer">Open 10-pp. PDF</a>
    <a class="toolbar-btn" href="./SOP-DOC-001-review-approval-release.docx" download>Download .docx</a>
    <a class="toolbar-btn" href="../diagrams/doc-release-lifecycle-flowchart.svg" target="_blank" rel="noopener noreferrer">Flowchart SVG</a>
    <a class="toolbar-btn" href="../checklist/pre-release-qa-checklist.pdf" target="_blank" rel="noopener noreferrer">QA Checklist PDF</a>
  </div>
</nav>
<main class="document">
  <header class="cover-banner" id="top">
    <div class="cover-kicker">Standard Operating Procedure · Enterprise Quality &amp; Documentation Governance</div>
    <h1>{html.escape(SD.DOC_META['title'])}</h1>
    <p class="cover-sub">{html.escape(SD.DOC_META['subtitle'])}</p>
  </header>

  <div class="section-label">Document Control Block</div>
  <div class="table-scroll">
  <table class="doc-control">
    <tbody>"""
    )

    for k1, v1, k2, v2 in SD.DOC_CONTROL_ROWS:
        parts.append(
            f"      <tr>"
            f"<td class=\"dc-key\">{html.escape(k1)}</td><td class=\"dc-val\">{html.escape(v1)}</td>"
            f"<td class=\"dc-key\">{html.escape(k2)}</td><td class=\"dc-val\">{html.escape(v2)}</td>"
            f"</tr>"
        )

    parts.append(
        """    </tbody>
  </table>
  </div>

  <div class="callout callout-audit">
    <div class="callout-title">CONTROLLED DOCUMENT NOTICE</div>
    <p>Verify that this SOP version matches the active Controlled Document Register before executing any release workflow. Uncontrolled printed copies are valid on the date of printing only. Companion 1-page verification tool: <code>CHK-DOC-001</code> (<code>checklist/pre-release-qa-checklist.pdf</code>).</p>
  </div>

  <nav class="toc-box" aria-label="Table of Contents">
    <h2>Table of Contents</h2>
    <ul class="toc-list">"""
    )

    for sec in SD.SECTIONS:
        parts.append(f'      <li><a href="#{sec["id"]}">{html.escape(sec["title"])}</a></li>')
        for sub in sec["subsections"]:
            parts.append(
                f'      <li style="padding-left:10pt;font-weight:400;"><a style="font-weight:400;color:#334155;" href="#{sub["id"]}">{html.escape(sub["title"])}</a></li>'
            )
    parts.append(
        '      <li><a href="#appendix-a">Appendix A: Lifecycle Flowchart (FIG-DOC-001)</a></li>'
    )
    parts.append("    </ul>\n  </nav>\n")

    # Start Section 1 cleanly on Page 2
    for s_idx, sec in enumerate(SD.SECTIONS):
        extra_cls = " page-break" if s_idx == 0 else ""
        parts.append(f'  <section class="sop-section{extra_cls}" id="{sec["id"]}">')
        parts.append(f'    <h1 class="chapter-title">{html.escape(sec["title"])}</h1>')
        for sub in sec["subsections"]:
            parts.append(f'    <h2 class="subsection-title" id="{sub["id"]}">{html.escape(sub["title"])}</h2>')
            for blk in sub["blocks"]:
                bt = blk["type"]
                if bt == "p":
                    parts.append(f'    <p>{html.escape(blk["text"])}</p>')
                elif bt == "bullets":
                    parts.append("    <ul>")
                    for item in blk["items"]:
                        if ": " in item:
                            lead, rest = item.split(": ", 1)
                            parts.append(f"      <li><strong>{html.escape(lead)}:</strong> {html.escape(rest)}</li>")
                        else:
                            parts.append(f"      <li>{html.escape(item)}</li>")
                    parts.append("    </ul>")
                elif bt == "steps":
                    parts.append("    <ol>")
                    for item in blk["items"]:
                        parts.append(f"      <li>{html.escape(item)}</li>")
                    parts.append("    </ol>")
                elif bt == "callout":
                    parts.append(
                        f'    <div class="callout callout-{blk["kind"]}">'
                        f'<div class="callout-title">{html.escape(blk["title"])}</div>'
                        f'<p>{html.escape(blk["text"])}</p></div>'
                    )
                elif bt == "table":
                    parts.append(f'    <div class="table-caption">{html.escape(blk["caption"])}</div>')
                    parts.append('    <div class="table-scroll">\n    <table>\n      <thead><tr>')
                    for h in blk["headers"]:
                        parts.append(f"        <th>{html.escape(h)}</th>")
                    parts.append("      </tr></thead>\n      <tbody>")
                    for row in blk["rows"]:
                        parts.append("        <tr>")
                        for c_i, cell_val in enumerate(row):
                            hdr_name = blk["headers"][c_i].lower()
                            nw = ' class="nowrap"' if hdr_name in ("gate", "version", "effective date", "effective sign-off date") else ""
                            if c_i == 0:
                                parts.append(f"          <td{nw}><strong>{html.escape(cell_val)}</strong></td>")
                            else:
                                parts.append(f"          <td{nw}>{html.escape(cell_val)}</td>")
                        parts.append("        </tr>")
                    parts.append("      </tbody>\n    </table>\n    </div>")
                elif bt == "raci":
                    parts.append(f'    <div class="table-caption">{html.escape(blk["caption"])}</div>')
                    parts.append('    <div class="table-scroll">\n    <table class="raci">\n      <thead><tr>')
                    for h in blk["headers"]:
                        parts.append(f"        <th>{html.escape(h)}</th>")
                    parts.append("      </tr></thead>\n      <tbody>")
                    for row in blk["rows"]:
                        parts.append("        <tr>")
                        for c_i, cell_val in enumerate(row):
                            if c_i == 0:
                                parts.append(f"          <td>{html.escape(cell_val)}</td>")
                            else:
                                parts.append(f'          <td class="raci-{cell_val}">{html.escape(cell_val)}</td>')
                        parts.append("        </tr>")
                    parts.append("      </tbody>\n    </table>\n    </div>")
        parts.append("  </section>")

    # Appendix A: Full-Page Embedded Vector SVG Flowchart
    parts.append(
        """  <section class="appendix-page" id="appendix-a">
    <h1 class="chapter-title">Appendix A: End-to-End Lifecycle Flowchart (FIG-DOC-001)</h1>
    <p>Figure 1 illustrates Gates 0 through 5, role swimlanes, mandatory quality decisions, defect rework loops, and the Emergency Hotfix fast-track. Companion 1-page verification tool: <code>CHK-DOC-001</code> (<code>checklist/pre-release-qa-checklist.pdf</code>).</p>
    <div class="flowchart-frame">
      <img src="../diagrams/doc-release-lifecycle-flowchart.svg" alt="SOP-DOC-001 End-to-End Technical Documentation Review, Approval, and Release Flowchart">
    </div>
  </section>
</main>
</body>
</html>
"""
    )

    DELIV_DIR.mkdir(parents=True, exist_ok=True)
    HTML_PATH.write_text("\n".join(parts), encoding="utf-8")


def find_browser() -> str:
    for candidate in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if candidate and Path(candidate).exists():
            return str(candidate)
    raise FileNotFoundError("No local Chrome/Edge browser found.")


def inject_pdf_bookmarks(raw_pdf: Path, out_pdf: Path) -> int:
    """Locate each section and subsection heading on its exact rendered page and
    write nested PDF /Outlines bookmarks via pypdf.
    """
    mupdf_doc = pymupdf.open(str(raw_pdf))
    page_texts = [page.get_text("text") for page in mupdf_doc]
    mupdf_doc.close()

    def find_page(needle: str, min_page: int = 1) -> int:
        # Normalize whitespace for reliable lookup
        norm = " ".join(needle.split())
        for idx in range(min_page, len(page_texts)):
            if norm in " ".join(page_texts[idx].split()):
                return idx
        return min_page

    reader = PdfReader(str(raw_pdf))
    writer = PdfWriter()
    for p in reader.pages:
        writer.add_page(p)

    count = 0
    writer.add_outline_item(title="Document Control & Table of Contents", page_number=0)
    count += 1

    last_page = 1
    for sec in SD.SECTIONS:
        spage = find_page(sec["title"], min_page=last_page)
        last_page = spage
        parent = writer.add_outline_item(title=sec["title"], page_number=spage)
        count += 1
        for sub in sec["subsections"]:
            sub_page = find_page(sub["title"], min_page=spage)
            writer.add_outline_item(title=sub["title"], page_number=sub_page, parent=parent)
            count += 1

    app_page = find_page("Appendix A: End-to-End Lifecycle Flowchart", min_page=last_page)
    writer.add_outline_item(title="Appendix A: End-to-End Lifecycle Flowchart (FIG-DOC-001)", page_number=app_page)
    count += 1

    writer.add_metadata(
        {
            "/Title": f"{SD.DOC_META['doc_id']} — {SD.DOC_META['title']}",
            "/Author": "Armen Vardanyan",
            "/Subject": "Enterprise Technical Documentation Review, Approval, and Release SOP",
        }
    )

    with out_pdf.open("wb") as f:
        writer.write(f)
    return count


def build_pdf() -> None:
    build_html_css()
    raw_pdf = DELIV_DIR / "_sop_raw.pdf"

    engine = "weasyprint"
    try:
        import weasyprint  # type: ignore

        weasyprint.HTML(filename=str(HTML_PATH)).write_pdf(str(raw_pdf))
    except Exception:
        engine = "chromium-headless+pypdf"
        browser = find_browser()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={raw_pdf}",
            HTML_PATH.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not raw_pdf.exists():
            raise RuntimeError(f"Failed rendering SOP PDF via headless browser: {res.stderr.strip()}")

    bookmarks = inject_pdf_bookmarks(raw_pdf, PDF_PATH)
    raw_pdf.unlink(missing_ok=True)

    doc = pymupdf.open(str(PDF_PATH))
    pages = len(doc)
    doc.close()
    print(
        f"PASS: Built bookmarked SOP PDF {PDF_PATH.relative_to(ROOT)} "
        f"({PDF_PATH.stat().st_size:,} bytes, {pages} pages, {bookmarks} nested bookmarks, engine={engine})"
    )


def main() -> int:
    if not FLOWCHART_SVG.exists() or not FLOWCHART_PNG.exists():
        raise FileNotFoundError("Run scripts/build_flowchart.py before scripts/build_sop.py.")
    build_docx()
    build_pdf()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
