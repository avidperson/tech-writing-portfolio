"""Single-source builder for the companion 1-page reusable Pre-Release QA Checklist (CHK-DOC-001)
referenced by SOP-DOC-001 (v2.0).

Outputs inside checklist/:
- pre-release-qa-checklist.md    (copy-pasteable PR / ticket template)
- pre-release-qa-checklist.docx  (editable 1-page Word form)
- pre-release-qa-checklist.html  (print-ready web version)
- styles.css
- pre-release-qa-checklist.pdf   (exact 1-page printable PDF)
"""

from __future__ import annotations

import html
import shutil
import subprocess
from pathlib import Path

import docx
import pymupdf
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
CHK_DIR = ROOT / "checklist"
MD_PATH = CHK_DIR / "pre-release-qa-checklist.md"
DOCX_PATH = CHK_DIR / "pre-release-qa-checklist.docx"
HTML_PATH = CHK_DIR / "pre-release-qa-checklist.html"
CSS_PATH = CHK_DIR / "styles.css"
PDF_PATH = CHK_DIR / "pre-release-qa-checklist.pdf"

CHECKLIST_SECTIONS = [
    (
        "A. Scope & Document Control (Gate 0 / Gate 4)",
        [
            ("A1", "Change ticket logged with Document ID, product version, and Release Tier (Major / Minor / Patch / Hotfix).", "G0"),
            ("A2", "Document Control block updated (incremented Version, Effective Date, Owner, Revision History row).", "G4"),
            ("A3", "Superseded version archival plan or OBSOLETE withdrawal action recorded for Gate 5.", "G5"),
        ],
    ),
    (
        "B. Technical Accuracy & Live Verification (Gate 1 / Gate 2)",
        [
            ("B1", "Every documented CLI command, API request, flag, and UI procedure executed against a live build.", "G1"),
            ("B2", "Zero invented parameters, unverified metrics, or unfinished placeholder copy/missing visuals.", "G1"),
            ("B3", "Architecture diagrams, tables, and code payloads match current production behavior and schemas.", "G2"),
            ("B4", "Independent Technical SME Pull Request approval recorded with tested build/commit SHA.", "G2"),
        ],
    ),
    (
        "C. Editorial, Formatting & Accessibility (Gate 3)",
        [
            ("C1", "Uses active voice, imperative task steps, bold UI labels, and monospace commands/paths/identifiers.", "G3"),
            ("C2", "Zero spelling/grammar defects; product names and terms match the approved terminology glossary.", "G3"),
            ("C3", "Semantic heading hierarchy (no skipped heading levels) and descriptive alt text on every image/SVG.", "G3"),
            ("C4", "High-contrast visuals, scannable tables, and self-descriptive link labels (no bare 'click here' links).", "G3"),
        ],
    ),
    (
        "D. Build, Link & Pagination Integrity (Gate 1 / Gate 3)",
        [
            ("D1", "Strict documentation build and style/schema linters exit cleanly with 0 errors and 0 warnings.", "G1"),
            ("D2", "100% of internal anchors, relative file paths, and external reference URLs verified reachable.", "G1"),
            ("D3", "Rendered HTML, DOCX, and PDF outputs inspected: 0 clipped tables, 0 orphan headings, 0 SVG overlaps.", "G3"),
            ("D4", "PDF nested outline bookmarks and Word TOC / running PAGE-NUMPAGES fields verified functional.", "G3"),
        ],
    ),
    (
        "E. Security, Privacy & Compliance (Gate 3 / Gate 4)",
        [
            ("E1", "All API keys, tokens, credentials, internal hostnames, and personal data redacted from examples/logs.", "G3"),
            ("E2", "Required safety callouts, privacy/licensing notices, and Compliance/Legal sign-off recorded (if flagged).", "G3"),
            ("E3", "Segregation of Duties verified: Author is not the sole Technical SME or sole Release Approver.", "G4"),
        ],
    ),
    (
        "F. Release Readiness & Audit Packet (Gate 4 / Gate 5)",
        [
            ("F1", "Latest PR commit SHA matches the SHA approved at Gates 2 and 3 (zero unreviewed late edits).", "G4"),
            ("F2", "Audit Packet destination, Git release tag format, and 24-hour live smoke-check owner assigned.", "G5"),
        ],
    ),
]


def build_markdown() -> None:
    lines = [
        "# Pre-Release QA Checklist (`CHK-DOC-001`)",
        "",
        "> Companion 1-page reusable checklist for **SOP-DOC-001 v2.0** (*Technical Documentation Review, Approval, and Release SOP*). Copy this checklist into Pull Request descriptions or attach the signed PDF/DOCX to the Gate 4 release ticket.",
        "",
        "## Release Metadata",
        "",
        "| Field | Value | Field | Value |",
        "| --- | --- | --- | --- |",
        "| **Document ID & Title** | `_________________` | **Target Version / Git Tag** | `_________________` |",
        "| **Change Ticket / PR URL** | `_________________` | **Release Tier** | `[ ] Major  [ ] Minor  [ ] Patch  [ ] Hotfix` |",
        "| **Author / Tech Writer** | `_________________` | **Compliance Flagged?** | `[ ] Yes (Legal Req.)  [ ] No` |",
        "| **Technical SME** | `_________________` | **Target Release Date** | `YYYY-MM-DD` |",
        "",
        "---",
        "",
    ]

    for sec_title, items in CHECKLIST_SECTIONS:
        lines.append(f"## {sec_title}")
        lines.append("")
        for code, desc, gate in items:
            lines.append(f"- [ ] **{code}** *(Gate {gate[1:]})*: {desc}")
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## Formal Waiver (Only If Non-Critical Gate 3 Item Deferred — Max 14 Calendar Days)",
            "",
            "- **Waived Item ID:** `____` | **Remediation Ticket:** `________` | **Expiry Date (`<= 14d`):** `YYYY-MM-DD` | **Doc Owner Approval:** `____________`",
            "- *Note: Waivers are strictly prohibited for items B1–B4, E1–E3, and F1.*",
            "",
            "## Gate Sign-Off Record",
            "",
            "| Gate / Role | Reviewer Name | Decision | Date / Commit SHA |",
            "| --- | --- | --- | --- |",
            "| **Gate 2 — Technical SME** | | `[ ] Approved  [ ] Changes Req.` | |",
            "| **Gate 3 — Editorial & Compliance QA** | | `[ ] Passed    [ ] Failed` | |",
            "| **Gate 4 — Release Approver** | | `[ ] Approved  [ ] Hold` | |",
            "",
        ]
    )
    MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"PASS: Wrote reusable Markdown checklist {MD_PATH.relative_to(ROOT)}")


def _shd(cell, fill_hex: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def _mar(cell, top=32, bottom=32, left=60, right=60) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for s, v in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        n = OxmlElement(f"w:{s}")
        n.set(qn("w:w"), str(v))
        n.set(qn("w:type"), "dxa")
        tcMar.append(n)
    tcPr.append(tcMar)


def _borders(table, color="CBD5E1") -> None:
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f"</w:tblBorders>"
        )
    )


def _row_props(row, is_header=False) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    if is_header:
        trPr.append(OxmlElement("w:tblHeader"))


def build_docx() -> None:
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    sec.top_margin = Inches(0.45)
    sec.bottom_margin = Inches(0.42)
    sec.left_margin = Inches(0.55)
    sec.right_margin = Inches(0.55)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(8.2)
    normal.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    normal.paragraph_format.space_after = Pt(2)
    normal.paragraph_format.line_spacing = 1.05

    # Banner
    b = doc.add_table(rows=1, cols=1)
    b.alignment = WD_TABLE_ALIGNMENT.CENTER
    b.autofit = False
    bc = b.cell(0, 0)
    bc.width = Inches(7.4)
    _shd(bc, "0F2942")
    _mar(bc, top=70, bottom=70, left=110, right=110)
    _row_props(b.rows[0])
    p = bc.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    r1 = p.add_run("CHK-DOC-001  ·  PRE-RELEASE DOCUMENTATION QA CHECKLIST (COMPANION TO SOP-DOC-001 v2.0)")
    r1.bold = True
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    p2 = bc.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run("Complete and attach to the Gate 4 Release Ticket prior to production merge. Retain signed copy in Gate 5 Audit Packet.")
    r2.font.size = Pt(7.8)
    r2.font.color.rgb = RGBColor(0xBA, 0xE6, 0xFD)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)

    # Release Metadata Block
    meta_rows = [
        ("Document ID / Title", "", "Version / Git Tag", ""),
        ("Ticket / PR URL", "", "Release Tier", "[ ] Major  [ ] Minor  [ ] Patch  [ ] Hotfix"),
        ("Author / SME", "", "Compliance Req.?", "[ ] Yes (Legal/Safety)   [ ] No"),
    ]
    mt = doc.add_table(rows=len(meta_rows), cols=4)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    mt.autofit = False
    _borders(mt)
    mw = [1.3, 2.35, 1.25, 2.5]
    for r_i, vals in enumerate(meta_rows):
        row = mt.rows[r_i]
        _row_props(row)
        for c_i, txt in enumerate(vals):
            cell = row.cells[c_i]
            cell.width = Inches(mw[c_i])
            _mar(cell, top=32, bottom=32, left=55, right=55)
            cp = cell.paragraphs[0]
            cp.paragraph_format.space_after = Pt(0)
            run = cp.add_run(txt)
            run.font.size = Pt(7.8)
            if c_i in (0, 2):
                _shd(cell, "E0F2FE")
                run.bold = True
                run.font.color.rgb = RGBColor(0x0F, 0x29, 0x42)

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_after = Pt(2)

    # Master Checklist Table
    total_rows = 1 + sum(1 + len(items) for _, items in CHECKLIST_SECTIONS)
    ct = doc.add_table(rows=total_rows, cols=4)
    ct.alignment = WD_TABLE_ALIGNMENT.CENTER
    ct.autofit = False
    _borders(ct)
    cw = [0.45, 5.15, 0.45, 1.35]

    hdr = ct.rows[0]
    _row_props(hdr, is_header=True)
    for idx, htxt in enumerate(["ID", "Verification Criterion", "Gate", "Status (Pass / Fail / N/A)"]):
        c = hdr.cells[idx]
        c.width = Inches(cw[idx])
        _shd(c, "0F2942")
        _mar(c, top=42, bottom=42, left=55, right=55)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        if idx in (0, 2, 3):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(htxt)
        r.bold = True
        r.font.size = Pt(7.8)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    r_ptr = 1
    for sec_title, items in CHECKLIST_SECTIONS:
        # Section subheader spanning 4 columns
        srow = ct.rows[r_ptr]
        _row_props(srow)
        merged = srow.cells[0].merge(srow.cells[3])
        _shd(merged, "E0F2FE")
        _mar(merged, top=28, bottom=28, left=60, right=60)
        sp_p = merged.paragraphs[0]
        sp_p.paragraph_format.space_after = Pt(0)
        sr = sp_p.add_run(sec_title)
        sr.bold = True
        sr.font.size = Pt(7.9)
        sr.font.color.rgb = RGBColor(0x0F, 0x29, 0x42)
        r_ptr += 1

        for idx, (code, desc, gate) in enumerate(items):
            irow = ct.rows[r_ptr]
            _row_props(irow)
            vals = [code, desc, gate, "[ ] P   [ ] F   [ ] N/A"]
            for c_i, val in enumerate(vals):
                cell = irow.cells[c_i]
                cell.width = Inches(cw[c_i])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                if idx % 2 == 1:
                    _shd(cell, "F8FAFC")
                _mar(cell, top=26, bottom=26, left=50, right=50)
                cp = cell.paragraphs[0]
                cp.paragraph_format.space_after = Pt(0)
                if c_i in (0, 2, 3):
                    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = cp.add_run(val)
                run.font.size = Pt(7.5)
                if c_i == 0:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0x03, 0x69, 0xA1)
            r_ptr += 1

    sp3 = doc.add_paragraph()
    sp3.paragraph_format.space_after = Pt(2)

    # Waiver + Sign-Off Table
    st = doc.add_table(rows=4, cols=4)
    st.alignment = WD_TABLE_ALIGNMENT.CENTER
    st.autofit = False
    _borders(st)
    sw = [1.85, 2.05, 1.85, 1.65]
    # Row 0: Waiver line merged
    wrow = st.rows[0]
    _row_props(wrow)
    wm = wrow.cells[0].merge(wrow.cells[3])
    _shd(wm, "FEF2F2")
    _mar(wm, top=32, bottom=32, left=60, right=60)
    wp = wm.paragraphs[0]
    wp.paragraph_format.space_after = Pt(0)
    wr1 = wp.add_run("Formal Waiver (Non-Critical G3 Only, <= 14d; Prohibited for B1–B4, E1–E3, F1): ")
    wr1.bold = True
    wr1.font.size = Pt(7.4)
    wr1.font.color.rgb = RGBColor(0x99, 0x1B, 0x1B)
    wr2 = wp.add_run("Item: ____  |  Ticket: ________  |  Expiry: ________  |  Doc Owner: ________")
    wr2.font.size = Pt(7.4)

    sign_rows = [
        ("Gate 2 — Technical SME", "Name: ____________________", "[ ] Approved  [ ] Rework", "Date / SHA: __________"),
        ("Gate 3 — Editorial / QA", "Name: ____________________", "[ ] Passed    [ ] Failed", "Date: ________________"),
        ("Gate 4 — Release Approver", "Name: ____________________", "[ ] Approved  [ ] Hold", "Date: ________________"),
    ]
    for s_i, vals in enumerate(sign_rows, start=1):
        row = st.rows[s_i]
        _row_props(row)
        for c_i, val in enumerate(vals):
            cell = row.cells[c_i]
            cell.width = Inches(sw[c_i])
            _mar(cell, top=34, bottom=34, left=55, right=55)
            cp = cell.paragraphs[0]
            cp.paragraph_format.space_after = Pt(0)
            run = cp.add_run(val)
            run.font.size = Pt(7.6)
            if c_i == 0:
                _shd(cell, "F0FDF4")
                run.bold = True
                run.font.color.rgb = RGBColor(0x16, 0x65, 0x34)

    doc.save(str(DOCX_PATH))
    print(f"PASS: Built editable 1-page checklist DOCX {DOCX_PATH.relative_to(ROOT)} ({DOCX_PATH.stat().st_size:,} bytes)")


def build_html_pdf() -> None:
    css = """/* ==========================================================================
   CHK-DOC-001: 1-Page Reusable Pre-Release QA Checklist (US Letter)
   ========================================================================== */

:root {
  --navy: #0f2942;
  --blue: #0369a1;
  --ink: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --font-sans: "Segoe UI", "Inter", system-ui, -apple-system, Arial, sans-serif;
  --font-mono: Consolas, "Cascadia Code", ui-monospace, monospace;
}

*, *::before, *::after { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  font-family: var(--font-sans);
  color: var(--ink);
  background: #e2e8f0;
  line-height: 1.25;
}

.page {
  width: 8.5in;
  height: 11in;
  margin: 0.25in auto;
  padding: 0.34in 0.42in;
  background: #ffffff;
  box-shadow: 0 8px 24px rgb(15 23 42 / 0.14);
  display: flex;
  flex-direction: column;
  gap: 7pt;
}

.banner {
  background: var(--navy);
  color: #ffffff;
  padding: 8pt 12pt;
  border-radius: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10pt;
}

.banner h1 {
  margin: 0 0 2pt 0;
  font-size: 11.5pt;
  font-weight: 800;
}

.banner p {
  margin: 0;
  font-size: 7.4pt;
  color: #bae6fd;
}

.badge {
  font-family: var(--font-mono);
  font-size: 8.2pt;
  font-weight: 700;
  background: var(--blue);
  color: #ffffff;
  padding: 4pt 8pt;
  border-radius: 4px;
  white-space: nowrap;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 7.4pt;
}

th, td {
  border: 0.7pt solid var(--border);
  padding: 2.8pt 5pt;
  text-align: left;
  vertical-align: middle;
}

table.meta td.k {
  background: #e0f2fe;
  color: var(--navy);
  font-weight: 700;
  width: 17%;
}

table.meta td.v {
  background: #ffffff;
  width: 33%;
}

table.checks thead th {
  background: var(--navy);
  color: #ffffff;
  font-size: 7.4pt;
  padding: 3.5pt 5pt;
}

table.checks tr.group td {
  background: #e0f2fe;
  color: var(--navy);
  font-weight: 800;
  font-size: 7.5pt;
  padding: 2.8pt 6pt;
}

table.checks tbody tr:nth-child(even) td {
  background: #f8fafc;
}

.col-id {
  width: 5.5%;
  text-align: center;
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--blue);
}

.col-gate {
  width: 6.5%;
  text-align: center;
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--muted);
}

.col-status {
  width: 18.5%;
  text-align: center;
  white-space: nowrap;
  font-family: var(--font-mono);
  font-size: 7.1pt;
}

.box {
  display: inline-block;
  width: 7.5pt;
  height: 7.5pt;
  border: 0.9pt solid #475569;
  border-radius: 1.5pt;
  vertical-align: -1pt;
  margin-right: 1.5pt;
}

.waiver {
  background: #fef2f2;
  border: 0.8pt solid #fca5a5;
  border-left: 3pt solid #b91c1c;
  border-radius: 4px;
  padding: 4.5pt 7pt;
  font-size: 7.1pt;
}

.waiver strong { color: #991b1b; }

table.signoff td.role {
  background: #f0fdf4;
  color: #166534;
  font-weight: 700;
  width: 24%;
}

.footer {
  margin-top: auto;
  display: flex;
  justify-content: space-between;
  font-size: 6.9pt;
  color: #64748b;
  border-top: 0.7pt solid var(--border);
  padding-top: 3pt;
}

@media print {
  @page { size: letter portrait; margin: 0; }
  html, body {
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .page {
    margin: 0;
    box-shadow: none;
    overflow: hidden;
  }
}
"""
    CSS_PATH.write_text(css, encoding="utf-8")

    rows_html: list[str] = []
    for sec_title, items in CHECKLIST_SECTIONS:
        rows_html.append(f'        <tr class="group"><td colspan="4">{html.escape(sec_title)}</td></tr>')
        for code, desc, gate in items:
            rows_html.append(
                f"        <tr>"
                f'<td class="col-id">{html.escape(code)}</td>'
                f"<td>{html.escape(desc)}</td>"
                f'<td class="col-gate">{html.escape(gate)}</td>'
                f'<td class="col-status"><span class="box"></span>P &nbsp;<span class="box"></span>F &nbsp;<span class="box"></span>N/A</td>'
                f"</tr>"
            )

    doc_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CHK-DOC-001 — Pre-Release Documentation QA Checklist</title>
  <link rel="stylesheet" href="./styles.css">
</head>
<body>
  <section class="page" aria-label="1-Page Pre-Release Documentation QA Checklist">
    <header class="banner">
      <div>
        <h1>Pre-Release Documentation QA Checklist</h1>
        <p>Mandatory Gate 3 / Gate 4 Verification Record · Companion to SOP-DOC-001 v2.0 (Retain signed copy in Gate 5 Audit Packet)</p>
      </div>
      <span class="badge">CHK-DOC-001 · v2.0</span>
    </header>

    <table class="meta">
      <tbody>
        <tr>
          <td class="k">Document ID / Title</td><td class="v">&nbsp;</td>
          <td class="k">Version / Git Tag</td><td class="v">&nbsp;</td>
        </tr>
        <tr>
          <td class="k">Ticket / PR URL</td><td class="v">&nbsp;</td>
          <td class="k">Release Tier</td><td class="v"><span class="box"></span>Major &nbsp;<span class="box"></span>Minor &nbsp;<span class="box"></span>Patch &nbsp;<span class="box"></span>Hotfix</td>
        </tr>
        <tr>
          <td class="k">Author / Tech SME</td><td class="v">&nbsp;</td>
          <td class="k">Compliance Flagged?</td><td class="v"><span class="box"></span>Yes (Legal/Safety Req.) &nbsp;<span class="box"></span>No</td>
        </tr>
      </tbody>
    </table>

    <table class="checks">
      <thead>
        <tr>
          <th style="text-align:center;">ID</th>
          <th>Verification Criterion (All Applicable Items Must Pass Before Gate 4 Sign-Off)</th>
          <th style="text-align:center;">Gate</th>
          <th style="text-align:center;">Result</th>
        </tr>
      </thead>
      <tbody>
{chr(10).join(rows_html)}
      </tbody>
    </table>

    <div class="waiver">
      <strong>Formal Waiver (Non-Critical Gate 3 Only · Max 14 Calendar Days — Prohibited for B1–B4, E1–E3, F1):</strong>
      Waived Item: ______ &nbsp;|&nbsp; Remediation Ticket: ____________ &nbsp;|&nbsp; Expiry Date: ____________ &nbsp;|&nbsp; Doc Owner Sign-Off: __________________
    </div>

    <table class="signoff">
      <tbody>
        <tr>
          <td class="role">Gate 2 — Technical SME</td>
          <td style="width:28%;">Name:</td>
          <td style="width:24%;"><span class="box"></span>Approved &nbsp;<span class="box"></span>Rework</td>
          <td style="width:24%;">Date / SHA:</td>
        </tr>
        <tr>
          <td class="role">Gate 3 — Editorial &amp; QA</td>
          <td>Name:</td>
          <td><span class="box"></span>Passed &nbsp;&nbsp;&nbsp;<span class="box"></span>Failed</td>
          <td>Date:</td>
        </tr>
        <tr>
          <td class="role">Gate 4 — Release Approver</td>
          <td>Name:</td>
          <td><span class="box"></span>Approved &nbsp;<span class="box"></span>Hold</td>
          <td>Date:</td>
        </tr>
      </tbody>
    </table>

    <footer class="footer">
      <span>SOP-DOC-001 v2.0 Companion Artifact · CHK-DOC-001 (Reusable Pre-Release QA Checklist)</span>
      <span>Page 1 of 1 · Controlled Template</span>
    </footer>
  </section>
</body>
</html>
"""
    HTML_PATH.write_text(doc_html, encoding="utf-8")

    browser = None
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if c and Path(c).exists():
            browser = str(c)
            break
    if not browser:
        raise FileNotFoundError("No local Chrome/Edge executable found.")

    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        HTML_PATH.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not PDF_PATH.exists():
        raise RuntimeError(f"Failed compiling checklist PDF: {res.stderr.strip()}")

    doc = pymupdf.open(str(PDF_PATH))
    pages = len(doc)
    doc.close()
    print(f"PASS: Compiled checklist PDF {PDF_PATH.relative_to(ROOT)} ({PDF_PATH.stat().st_size:,} bytes, {pages} page)")
    if pages != 1:
        raise RuntimeError(f"Expected exact 1-page checklist PDF, got {pages} pages")


def main() -> int:
    CHK_DIR.mkdir(parents=True, exist_ok=True)
    build_markdown()
    build_docx()
    build_html_pdf()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
