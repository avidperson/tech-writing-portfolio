"""Single-sourced generator for the rebuilt DS18B20 Engineering Handbook.

Builds BOTH outputs from scripts/handbook_data.py:
  1. Editable Word document: after-deliverables/DS18B20-engineering-handbook.docx
     (Word Heading styles, keep_with_next anti-orphan rules, rebuilt bordered/shaded
      tables with tblHeader & cantSplit, callout boxes, running headers/footers with
      PAGE/NUMPAGES fields, and a dynamic Word TOC field with updateFields enabled.)
  2. Matching bookmarked PDF: after-deliverables/DS18B20-engineering-handbook.pdf
     (Generated from semantic HTML5 + print CSS via WeasyPrint when GTK/Pango is
      installed, or headless Chromium + pypdf nested PDF outline bookmark injection
      on Windows hosts without GTK3 runtime.)
"""

from __future__ import annotations

import html
import shutil
import subprocess
import sys
from pathlib import Path

import docx
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
import pymupdf
from pypdf import PdfReader, PdfWriter

from handbook_data import CHAPTERS, DOC_META

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "after-deliverables"
DOCX_PATH = OUT_DIR / "DS18B20-engineering-handbook.docx"
HTML_PATH = OUT_DIR / "handbook.html"
CSS_PATH = OUT_DIR / "handbook.css"
PDF_PATH = OUT_DIR / "DS18B20-engineering-handbook.pdf"

NAVY = RGBColor(0x0C, 0x4A, 0x6E)
ACCENT = RGBColor(0x02, 0x84, 0xC7)
INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)

CALLOUT_STYLE = {
    "WARNING": ("FEF2F2", "B91C1C", "7F1D1D"),
    "CAUTION": ("FFFBEB", "B45309", "78350F"),
    "IMPORTANT": ("EEF2FF", "4338CA", "312E81"),
    "TIP": ("F0FDF4", "15803D", "14532D"),
}


# ---------------------------------------------------------------------------
# DOCX XML Helpers
# ---------------------------------------------------------------------------
def set_cell_shading(cell, fill_hex: str) -> None:
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def mark_row_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))


def prevent_row_split(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_field(paragraph, field_code: str, fallback_text: str = "") -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_code} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    if fallback_text:
        t = OxmlElement("w:t")
        t.text = fallback_text
        run._r.append(t)
    run._r.append(fld_end)


def enable_update_fields_on_open(doc: Document) -> None:
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def add_callout_box(doc: Document, kind: str, title: str, body: str) -> None:
    bg_hex, border_hex, text_hex = CALLOUT_STYLE.get(kind, ("F0F9FF", "0284C7", "0C4A6E"))
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
            f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
            f"</w:tcBorders>"
        )
    )
    prevent_row_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r_head = p.add_run(f"{kind}: {title}")
    r_head.bold = True
    r_head.font.size = Pt(9.5)
    r_head.font.color.rgb = RGBColor.from_string(text_hex)

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    r_body = p2.add_run(body)
    r_body.font.size = Pt(9.2)
    r_body.font.color.rgb = INK

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, spec: dict) -> None:
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    r_cap = cap.add_run(spec["caption"])
    r_cap.bold = True
    r_cap.font.size = Pt(9.5)
    r_cap.font.color.rgb = NAVY

    headers = spec["headers"]
    rows = spec["rows"]
    widths = spec.get("col_widths")

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Header row
    hdr_row = tbl.rows[0]
    mark_row_header(hdr_row)
    for idx, h_text in enumerate(headers):
        cell = hdr_row.cells[idx]
        if widths:
            cell.width = Inches(widths[idx])
        set_cell_shading(cell, "0C4A6E")
        set_cell_margins(cell, top=85, bottom=85, left=95, right=95)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(h_text)
        run.bold = True
        run.font.size = Pt(8.6)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        prevent_row_split(row)
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            if widths:
                cell.width = Inches(widths[c_idx])
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=95, right=95)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(val)
            run.font.size = Pt(8.5)
            run.font.color.rgb = INK
            if c_idx == 0:
                run.bold = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(5)


def build_docx() -> None:
    doc = Document()
    enable_update_fields_on_open(doc)

    # Page setup: US Letter, 1.0 in margins -> 6.5 in content width
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.85)
    sec.bottom_margin = Inches(0.85)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    sec.different_first_page_header_footer = True

    # Configure base styles
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10)
    normal.font.color.rgb = INK
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(5)

    for level, size, color, before in (
        ("Heading 1", 16, NAVY, 14),
        ("Heading 2", 12, ACCENT, 10),
        ("Heading 3", 10.5, NAVY, 8),
    ):
        st = doc.styles[level]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.keep_with_next = True

    # Running Header & Footer (pages 2+)
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = hdr.add_run("DS18B20 1-Wire Digital Thermometer — Engineering Reference Handbook")
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.color.rgb = MUTED

    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_f1 = ftr.add_run("Overhauled Edition 2.0 (Source: Rev. 042208)   |   Page ")
    r_f1.font.size = Pt(8.5)
    r_f1.font.color.rgb = MUTED
    add_field(ftr, "PAGE", "1")
    r_f2 = ftr.add_run(" of ")
    r_f2.font.size = Pt(8.5)
    r_f2.font.color.rgb = MUTED
    add_field(ftr, "NUMPAGES", "1")

    # ---------------- COVER PAGE ----------------
    p_eyebrow = doc.add_paragraph()
    p_eyebrow.paragraph_format.space_before = Pt(36)
    p_eyebrow.paragraph_format.space_after = Pt(4)
    r_eb = p_eyebrow.add_run("LEGACY TECHNICAL MANUAL OVERHAUL · HARDWARE REFERENCE HANDBOOK")
    r_eb.bold = True
    r_eb.font.size = Pt(9.5)
    r_eb.font.color.rgb = ACCENT

    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(6)
    r_t = p_title.add_run(DOC_META["title"])
    r_t.bold = True
    r_t.font.size = Pt(24)
    r_t.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.paragraph_format.space_after = Pt(18)
    r_s = p_sub.add_run(DOC_META["subtitle"])
    r_s.font.size = Pt(13)
    r_s.font.color.rgb = MUTED

    add_styled_table(
        doc,
        {
            "caption": "Executive Hardware Specification Summary",
            "headers": ["Key Parameter", "Verified Specification"],
            "col_widths": [2.25, 4.25],
            "rows": [[k, v] for k, v in DOC_META["quick_specs"]],
        },
    )

    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.space_before = Pt(14)
    for line in (
        f"Edition: {DOC_META['edition']}",
        f"Source Baseline: {DOC_META['source_ref']}",
        f"Author: {DOC_META['author']}",
    ):
        rm = p_meta.add_run(line + "\n")
        rm.font.size = Pt(9.2)
        rm.font.color.rgb = MUTED

    # ---------------- TABLE OF CONTENTS PAGE ----------------
    doc.add_page_break()
    h_toc = doc.add_heading("Table of Contents", level=1)
    h_toc.paragraph_format.space_before = Pt(0)
    p_toc_note = doc.add_paragraph(
        "Word updates page numbers automatically when opened (right-click -> Update Field to refresh)."
    )
    p_toc_note.runs[0].font.size = Pt(8.8)
    p_toc_note.runs[0].font.color.rgb = MUTED

    p_toc = doc.add_paragraph()
    add_field(
        p_toc,
        'TOC \\o "1-2" \\h \\z \\u',
        "Right-click and choose Update Field in Microsoft Word to populate page numbers.",
    )

    # Static fallback chapter index right below TOC field for viewers that don't evaluate Word fields
    p_idx = doc.add_paragraph()
    p_idx.paragraph_format.space_before = Pt(10)
    r_ih = p_idx.add_run("Handbook Chapter Outline")
    r_ih.bold = True
    r_ih.font.size = Pt(10)
    r_ih.font.color.rgb = NAVY
    for ch in CHAPTERS:
        p_ch = doc.add_paragraph(style="List Bullet")
        p_ch.paragraph_format.space_after = Pt(2)
        r_c = p_ch.add_run(f"Chapter {ch['number']}: {ch['title']}")
        r_c.bold = True
        r_c.font.size = Pt(9.5)

    # ---------------- CHAPTERS ----------------
    for ch in CHAPTERS:
        doc.add_page_break()
        doc.add_heading(f"Chapter {ch['number']}: {ch['title']}", level=1)
        p_intro = doc.add_paragraph(ch["intro"])
        p_intro.paragraph_format.space_after = Pt(8)

        for section in ch["sections"]:
            doc.add_heading(section["title"], level=2)
            for para in section.get("paragraphs", []):
                doc.add_paragraph(para)
            for bullet in section.get("bullets", []):
                pb = doc.add_paragraph(style="List Bullet")
                pb.paragraph_format.space_after = Pt(3)
                pb.add_run(bullet)
            if "table" in section:
                add_styled_table(doc, section["table"])
            for callout in section.get("callouts", []):
                add_callout_box(doc, callout["type"], callout["title"], callout["body"])

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc.save(DOCX_PATH)
    print(f"PASS: Built editable Word handbook {DOCX_PATH.relative_to(ROOT)} ({DOCX_PATH.stat().st_size:,} bytes)")


# ---------------------------------------------------------------------------
# HTML/CSS + Bookmarked PDF Builder
# ---------------------------------------------------------------------------
def build_html_and_css() -> None:
    css = """/* ==========================================================================
   DS18B20 Engineering Reference Handbook — Print-Ready HTML/CSS Stylesheet
   ========================================================================== */

@page {
  size: letter;
  margin: 0.78in 0.72in 0.82in 0.72in;
  @top-right {
    content: "DS18B20 1-Wire Digital Thermometer — Engineering Handbook";
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
  }
  @bottom-left {
    content: "Overhauled Edition 2.0 (Baseline: Rev. 042208)";
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Segoe UI", system-ui, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
  }
}

@page :first {
  @top-right { content: none; }
  @bottom-left { content: none; }
  @bottom-right { content: none; }
}

:root {
  --navy: #0c4a6e;
  --accent: #0284c7;
  --ink: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --subtle: #f8fafc;
  --font-sans: "Inter", "Segoe UI", system-ui, -apple-system, Roboto, sans-serif;
  --font-mono: "JetBrains Mono", "Cascadia Code", ui-monospace, Consolas, monospace;
}

*, *::before, *::after { box-sizing: border-box; }

body {
  margin: 0;
  font-family: var(--font-sans);
  color: var(--ink);
  background: #ffffff;
  font-size: 9.4pt;
  line-height: 1.5;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

.cover {
  min-height: 9.1in;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 0.2in 0;
  break-after: page;
  page-break-after: always;
}

.cover-banner {
  background: var(--navy);
  color: #ffffff;
  padding: 0.34in 0.36in;
  border-radius: 8px;
  border-bottom: 5px solid var(--accent);
}

.eyebrow {
  margin: 0 0 0.08in;
  font-size: 8pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #bae6fd;
}

.cover-banner h1 {
  margin: 0 0 0.08in;
  font-size: 21pt;
  line-height: 1.2;
}

.cover-banner .subtitle {
  margin: 0;
  font-size: 11pt;
  color: #e2e8f0;
}

.cover-meta {
  border-top: 1.5px solid var(--border);
  padding-top: 0.14in;
  font-size: 8.4pt;
  color: var(--muted);
}

.cover-meta p { margin: 2pt 0; }

.toc-page {
  break-after: page;
  page-break-after: always;
}

.toc-list {
  list-style: none;
  padding: 0;
  margin: 0.12in 0 0;
}

.toc-ch {
  margin-bottom: 0.11in;
  padding-bottom: 0.08in;
  border-bottom: 1px solid #e2e8f0;
}

.toc-ch > a {
  font-weight: 700;
  font-size: 10pt;
  color: var(--navy);
  text-decoration: none;
}

.toc-sub {
  list-style: none;
  padding-left: 0.22in;
  margin: 0.04in 0 0;
}

.toc-sub li {
  margin: 2pt 0;
  font-size: 8.8pt;
}

.toc-sub a {
  color: var(--muted);
  text-decoration: none;
}

.chapter {
  break-before: page;
  page-break-before: always;
}

h1.ch-title {
  margin: 0 0 0.1in;
  font-size: 15.5pt;
  color: var(--navy);
  border-bottom: 2.5px solid var(--accent);
  padding-bottom: 0.06in;
  break-after: avoid;
  page-break-after: avoid;
}

h2.sec-title {
  margin: 0.18in 0 0.07in;
  font-size: 11.4pt;
  color: var(--accent);
  break-after: avoid;
  page-break-after: avoid;
}

.ch-intro {
  background: var(--subtle);
  border-left: 3.5px solid var(--accent);
  padding: 0.09in 0.14in;
  border-radius: 4px;
  color: #1e293b;
  margin: 0 0 0.14in;
}

p {
  margin: 0 0 0.08in;
  orphans: 3;
  widows: 3;
}

ul {
  margin: 0 0 0.1in;
  padding-left: 0.22in;
}

li {
  margin-bottom: 3pt;
}

.table-wrap {
  margin: 0.1in 0 0.14in;
}

.table-caption {
  font-size: 8.8pt;
  font-weight: 700;
  color: var(--navy);
  margin: 0 0 4pt;
  break-after: avoid;
  page-break-after: avoid;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.1pt;
  table-layout: fixed;
}

thead {
  display: table-header-group;
}

tr {
  break-inside: avoid;
  page-break-inside: avoid;
}

th, td {
  border: 1px solid var(--border);
  padding: 4.5pt 6pt;
  text-align: left;
  vertical-align: top;
  overflow-wrap: break-word;
}

thead th {
  background: var(--navy);
  color: #ffffff;
  font-weight: 700;
  font-size: 7.8pt;
  border-color: var(--navy);
}

tbody tr:nth-child(even) {
  background: var(--subtle);
}

tbody td:first-child {
  font-weight: 600;
}

.callout {
  margin: 0.1in 0 0.12in;
  padding: 0.09in 0.13in;
  border-radius: 5px;
  border: 1px solid var(--border);
  border-left-width: 4px;
  break-inside: avoid;
  page-break-inside: avoid;
}

.callout-title {
  margin: 0 0 3pt;
  font-size: 8.8pt;
  font-weight: 800;
  letter-spacing: 0.01em;
}

.callout p:last-child {
  margin-bottom: 0;
  font-size: 8.6pt;
}

.callout-WARNING { background: #fef2f2; border-color: #fca5a5; border-left-color: #b91c1c; }
.callout-WARNING .callout-title { color: #7f1d1d; }
.callout-CAUTION { background: #fffbeb; border-color: #fcd34d; border-left-color: #b45309; }
.callout-CAUTION .callout-title { color: #78350f; }
.callout-IMPORTANT { background: #eef2ff; border-color: #a5b4fc; border-left-color: #4338ca; }
.callout-IMPORTANT .callout-title { color: #312e81; }
.callout-TIP { background: #f0fdf4; border-color: #86efac; border-left-color: #15803d; }
.callout-TIP .callout-title { color: #14532d; }

.section-block {
  break-inside: auto;
}
"""
    CSS_PATH.write_text(css, encoding="utf-8")

    def esc(s: str) -> str:
        return html.escape(s, quote=True)

    def render_table(spec: dict) -> str:
        widths = spec.get("col_widths")
        total_w = sum(widths) if widths else len(spec["headers"])
        colgroup = ""
        if widths:
            cols = "".join(f'<col style="width:{w / total_w * 100:.1f}%">' for w in widths)
            colgroup = f"<colgroup>{cols}</colgroup>"
        ths = "".join(f"<th>{esc(h)}</th>" for h in spec["headers"])
        trs = []
        for r in spec["rows"]:
            tds = "".join(f"<td>{esc(c)}</td>" for c in r)
            trs.append(f"<tr>{tds}</tr>")
        return (
            f'<div class="table-wrap">'
            f'<p class="table-caption">{esc(spec["caption"])}</p>'
            f"<table>{colgroup}<thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>"
            f"</div>"
        )

    quick_spec_table = render_table(
        {
            "caption": "Executive Hardware Specification Summary",
            "headers": ["Key Parameter", "Verified Specification"],
            "col_widths": [2.25, 4.25],
            "rows": [[k, v] for k, v in DOC_META["quick_specs"]],
        }
    )

    toc_items = []
    for ch in CHAPTERS:
        subs = "".join(
            f'<li><a href="#{s["id"]}">{esc(s["title"])}</a></li>' for s in ch["sections"]
        )
        toc_items.append(
            f'<li class="toc-ch"><a href="#{ch["id"]}">Chapter {ch["number"]}: {esc(ch["title"])}</a>'
            f'<ul class="toc-sub">{subs}</ul></li>'
        )

    chapter_blocks = []
    for ch in CHAPTERS:
        sec_html = []
        for sec in ch["sections"]:
            parts = [f'<div class="section-block" id="{sec["id"]}"><h2 class="sec-title">{esc(sec["title"])}</h2>']
            for para in sec.get("paragraphs", []):
                parts.append(f"<p>{esc(para)}</p>")
            if sec.get("bullets"):
                lis = "".join(f"<li>{esc(b)}</li>" for b in sec["bullets"])
                parts.append(f"<ul>{lis}</ul>")
            if "table" in sec:
                parts.append(render_table(sec["table"]))
            for c in sec.get("callouts", []):
                parts.append(
                    f'<div class="callout callout-{c["type"]}">'
                    f'<p class="callout-title">{esc(c["type"])}: {esc(c["title"])}</p>'
                    f'<p>{esc(c["body"])}</p></div>'
                )
            parts.append("</div>")
            sec_html.append("\n".join(parts))

        chapter_blocks.append(
            f'<section class="chapter" id="{ch["id"]}">'
            f'<h1 class="ch-title">Chapter {ch["number"]}: {esc(ch["title"])}</h1>'
            f'<p class="ch-intro">{esc(ch["intro"])}</p>'
            f"{''.join(sec_html)}"
            f"</section>"
        )

    full_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{esc(DOC_META["title"])} — Engineering Handbook</title>
  <link rel="stylesheet" href="./handbook.css">
</head>
<body>
  <section class="cover" id="cover">
    <div class="cover-banner">
      <p class="eyebrow">Legacy Technical Manual Overhaul · Hardware Reference Handbook</p>
      <h1>{esc(DOC_META["title"])}</h1>
      <p class="subtitle">{esc(DOC_META["subtitle"])}</p>
    </div>
    {quick_spec_table}
    <div class="cover-meta">
      <p><strong>Edition:</strong> {esc(DOC_META["edition"])}</p>
      <p><strong>Source Baseline:</strong> {esc(DOC_META["source_ref"])}</p>
      <p><strong>Author:</strong> {esc(DOC_META["author"])}</p>
    </div>
  </section>

  <section class="toc-page" id="toc">
    <h1 class="ch-title">Table of Contents</h1>
    <ul class="toc-list">{"".join(toc_items)}</ul>
  </section>

  {"".join(chapter_blocks)}
</body>
</html>
"""
    HTML_PATH.write_text(full_html, encoding="utf-8")


def find_browser() -> str:
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if c and Path(c).exists():
            return str(c)
    raise FileNotFoundError("No local Chrome/Edge executable found.")


def inject_pdf_bookmarks(raw_pdf: Path, final_pdf: Path) -> int:
    """Locate exact page numbers for every chapter/section via PyMuPDF and write
    nested PDF /Outlines bookmarks using pypdf.
    """
    mupdf_doc = pymupdf.open(str(raw_pdf))
    page_texts = [page.get_text("text") for page in mupdf_doc]
    mupdf_doc.close()

    def find_page(needle: str, start_idx: int = 2) -> int:
        for i in range(start_idx, len(page_texts)):
            if needle in page_texts[i]:
                return i
        for i, txt in enumerate(page_texts):
            if needle in txt:
                return i
        return 0

    reader = PdfReader(str(raw_pdf))
    writer = PdfWriter()
    writer.append(reader)
    writer.add_metadata(
        {
            "/Title": f"{DOC_META['title']} — Engineering Handbook",
            "/Author": "Armen Vardanyan",
            "/Subject": "Legacy DS18B20 Datasheet Overhaul (Project 04)",
        }
    )

    count = 0
    writer.add_outline_item(title="Cover & Executive Specifications", page_number=0)
    count += 1
    writer.add_outline_item(title="Table of Contents", page_number=1)
    count += 1

    for ch in CHAPTERS:
        ch_label = f"Chapter {ch['number']}: {ch['title']}"
        ch_page = find_page(ch_label, start_idx=2)
        parent = writer.add_outline_item(title=ch_label, page_number=ch_page)
        count += 1
        for sec in ch["sections"]:
            sec_page = find_page(sec["title"], start_idx=ch_page)
            writer.add_outline_item(title=sec["title"], page_number=sec_page, parent=parent)
            count += 1

    with final_pdf.open("wb") as fh:
        writer.write(fh)
    return count


def build_pdf() -> str:
    build_html_and_css()
    raw_pdf = OUT_DIR / "_tmp_handbook.pdf"

    # Attempt WeasyPrint first (native CSS Paged Media + bookmarks when GTK3/Pango is available)
    engine = "weasyprint"
    try:
        import weasyprint  # type: ignore

        weasyprint.HTML(str(HTML_PATH)).write_pdf(str(raw_pdf))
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
            raise RuntimeError(f"Chromium PDF compile failed: {res.stderr.strip()}")

    bm_count = inject_pdf_bookmarks(raw_pdf, PDF_PATH)
    raw_pdf.unlink(missing_ok=True)
    doc = pymupdf.open(str(PDF_PATH))
    pages = len(doc)
    doc.close()
    print(
        f"PASS: Built bookmarked PDF {PDF_PATH.relative_to(ROOT)} "
        f"({PDF_PATH.stat().st_size:,} bytes, {pages} pages, {bm_count} nested PDF bookmarks, engine={engine})"
    )
    return engine


def main() -> int:
    build_docx()
    build_pdf()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
