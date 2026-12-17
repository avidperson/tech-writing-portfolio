"""Render cropped high-resolution Before & After PNG spreads from the legacy
DS18B20 PDF and the rebuilt handbook PDF, and compile a 2-page annotated
visual comparison showcase PDF.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
BEFORE_PDF = ROOT / "source-before" / "DS18B20-datasheet-before.pdf"
AFTER_PDF = ROOT / "after-deliverables" / "DS18B20-engineering-handbook.pdf"
SHOWCASE_DIR = ROOT / "comparison-showcase"
ASSETS_DIR = SHOWCASE_DIR / "assets"
SHOWCASE_HTML = SHOWCASE_DIR / "before-after-comparison.html"
SHOWCASE_CSS = SHOWCASE_DIR / "styles.css"
SHOWCASE_PDF = SHOWCASE_DIR / "before-after-comparison.pdf"


def render_crop(pdf_path: Path, page_index: int, clip_fracs: tuple[float, float, float, float], out_png: Path, zoom: float = 2.4) -> None:
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_index]
    r = page.rect
    x0 = r.x0 + r.width * clip_fracs[0]
    y0 = r.y0 + r.height * clip_fracs[1]
    x1 = r.x0 + r.width * clip_fracs[2]
    y1 = r.y0 + r.height * clip_fracs[3]
    clip = pymupdf.Rect(x0, y0, x1, y1)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
    pix.save(str(out_png))
    doc.close()
    print(f"PASS: Rendered {out_png.relative_to(ROOT)} ({pix.width}x{pix.height}, {out_png.stat().st_size:,} bytes)")


def write_showcase_html_css() -> None:
    css = """/* ==========================================================================
   2-Page Annotated Before & After Visual Comparison Showcase (US Letter)
   ========================================================================== */

:root {
  --navy: #0c4a6e;
  --accent: #0284c7;
  --crimson: #b91c1c;
  --emerald: #15803d;
  --ink: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --surface: #ffffff;
  --subtle: #f8fafc;
  --font-sans: "Inter", "Segoe UI", system-ui, -apple-system, Roboto, sans-serif;
  --font-mono: "JetBrains Mono", "Cascadia Code", ui-monospace, Consolas, monospace;
}

*, *::before, *::after { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  font-family: var(--font-sans);
  color: var(--ink);
  background: #e2e8f0;
  line-height: 1.38;
}

.doc-toolbar {
  width: min(8.5in, calc(100% - 24px));
  margin: 18px auto 0;
  padding: 12px 16px;
  background: #0f172a;
  color: #f8fafc;
  border-radius: 8px;
  box-shadow: 0 6px 18px rgb(15 23 42 / 0.16);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px 14px;
}

.doc-toolbar-meta {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.doc-toolbar-title {
  font-size: 13px;
  font-weight: 700;
  color: #ffffff;
}

.doc-toolbar-sub {
  font-size: 11.5px;
  color: #94a3b8;
}

.doc-toolbar-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.toolbar-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 7px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  text-decoration: none;
  border: 1px solid #334155;
  background: #1e293b;
  color: #f1f5f9;
  transition: background 0.15s ease, border-color 0.15s ease;
}

.toolbar-btn:hover {
  background: #334155;
  border-color: #64748b;
}

.toolbar-btn-primary {
  background: #0284c7;
  border-color: #0284c7;
  color: #ffffff;
}

.toolbar-btn-primary:hover {
  background: #0369a1;
  border-color: #0369a1;
}

.sheet {
  width: min(8.5in, calc(100% - 24px));
  min-height: 11in;
  margin: 0.24in auto 0.3in;
  padding: 0.28in 0.34in;
  background: var(--surface);
  box-shadow: 0 8px 24px rgb(15 23 42 / 0.14);
  display: flex;
  flex-direction: column;
  gap: 0.12in;
}

.banner {
  background: var(--navy);
  color: #ffffff;
  padding: 0.1in 0.16in;
  border-radius: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.14in;
}

.banner h1 {
  margin: 0;
  font-size: 11.2pt;
  font-weight: 800;
}

.banner .tag {
  font-family: var(--font-mono);
  font-size: 7.8pt;
  color: #bae6fd;
  white-space: nowrap;
}

.pair-card {
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.09in 0.11in;
  background: var(--subtle);
  display: flex;
  flex-direction: column;
  gap: 0.07in;
}

.pair-title {
  margin: 0;
  font-size: 9.2pt;
  font-weight: 800;
  color: var(--navy);
  border-bottom: 1.5px solid var(--accent);
  padding-bottom: 2.5pt;
}

.spread-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.12in;
}

.shot-box {
  background: #ffffff;
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 0.05in;
  display: flex;
  flex-direction: column;
  gap: 0.04in;
}

.shot-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 7.4pt;
  font-weight: 700;
}

.pill {
  display: inline-block;
  padding: 1pt 6pt;
  border-radius: 999px;
  font-size: 7pt;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}

.pill-before { background: #fef2f2; color: #991b1b; border: 1px solid #fca5a5; }
.pill-after  { background: #f0fdf4; color: #166534; border: 1px solid #86efac; }

.shot-box img {
  display: block;
  width: 100%;
  max-height: 2.82in;
  object-fit: contain;
  object-position: top center;
  border: 1px solid #e2e8f0;
  border-radius: 3px;
  background: #ffffff;
}

.page2 .shot-box img {
  max-height: 3.15in;
}

.annotations {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.08in;
  font-size: 7.3pt;
  color: var(--muted);
}

.note-item {
  background: #ffffff;
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: 4px;
  padding: 4pt 6pt;
}

.note-item strong {
  color: var(--ink);
}

.table-scroll {
  width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

table.scorecard {
  width: 100%;
  border-collapse: collapse;
  font-size: 7.5pt;
  background: #ffffff;
}

table.scorecard th, table.scorecard td {
  border: 1px solid var(--border);
  padding: 3.5pt 5.5pt;
  text-align: left;
  vertical-align: top;
}

table.scorecard thead th {
  background: var(--navy);
  color: #ffffff;
  font-size: 7.3pt;
}

table.scorecard tbody tr:nth-child(even) {
  background: var(--subtle);
}

.sheet-footer {
  margin-top: auto;
  display: flex;
  justify-content: space-between;
  font-size: 7pt;
  color: #64748b;
  border-top: 1px solid var(--border);
  padding-top: 4pt;
}

@media screen and (max-width: 780px) {
  .doc-toolbar {
    margin: 12px auto 0;
    padding: 12px;
  }
  .doc-toolbar-actions {
    width: 100%;
  }
  .toolbar-btn {
    flex: 1 1 auto;
    font-size: 11.5px;
    padding: 8px 10px;
  }
  .sheet {
    min-height: auto;
    margin: 12px auto 18px;
    padding: 14px;
    gap: 12px;
  }
  .banner {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
    padding: 10px 12px;
  }
  .banner h1 {
    font-size: 14px;
    line-height: 1.3;
  }
  .banner .tag {
    white-space: normal;
    font-size: 10.5px;
  }
  .pair-card {
    padding: 10px;
    gap: 10px;
  }
  .pair-title {
    font-size: 13px;
  }
  .spread-grid {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  .shot-head {
    flex-wrap: wrap;
    gap: 4px 8px;
    font-size: 11px;
  }
  .shot-box img,
  .page2 .shot-box img {
    max-height: none;
  }
  .annotations {
    grid-template-columns: 1fr;
    gap: 8px;
    font-size: 12px;
  }
  .note-item {
    padding: 8px 10px;
  }
  table.scorecard {
    min-width: 520px;
    font-size: 11.5px;
  }
  table.scorecard th,
  table.scorecard td {
    padding: 6px 8px;
  }
  .sheet-footer {
    flex-direction: column;
    gap: 4px;
    font-size: 10.5px;
  }
}

@media print {
  @page { size: letter; margin: 0; }
  html, body {
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .doc-toolbar {
    display: none !important;
  }
  .table-scroll {
    overflow: visible;
  }
  .sheet {
    width: 8.5in;
    height: 11in;
    min-height: 0;
    margin: 0;
    padding: 0.26in 0.34in;
    box-shadow: none;
    overflow: hidden;
    break-after: page;
    page-break-after: always;
  }
  .sheet:last-child {
    break-after: auto;
    page-break-after: auto;
  }
}
"""
    SHOWCASE_CSS.write_text(css, encoding="utf-8")

    html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Before &amp; After Visual Overhaul Comparison — DS18B20 Handbook</title>
  <link rel="stylesheet" href="./styles.css">
</head>
<body>
  <nav class="doc-toolbar" aria-label="Project Deliverables">
    <div class="doc-toolbar-meta">
      <span class="doc-toolbar-title">DS18B20 Hardware Datasheet Overhaul — Full Deliverables</span>
      <span class="doc-toolbar-sub">Open or download the rebuilt 16-page handbook, editable Word source, or original 22-page legacy datasheet</span>
    </div>
    <div class="doc-toolbar-actions">
      <a class="toolbar-btn toolbar-btn-primary" href="../after-deliverables/DS18B20-engineering-handbook.pdf" target="_blank" rel="noopener noreferrer">Open 16-pp. Rebuilt PDF</a>
      <a class="toolbar-btn" href="../after-deliverables/DS18B20-engineering-handbook.docx" download>Download .docx</a>
      <a class="toolbar-btn" href="./before-after-comparison.pdf" target="_blank" rel="noopener noreferrer">2-pp. Comparison PDF</a>
      <a class="toolbar-btn" href="../source-before/DS18B20-datasheet-before.pdf" target="_blank" rel="noopener noreferrer">Legacy PDF (22 pp.)</a>
    </div>
  </nav>

  <!-- ==================== PAGE 1: SPREADS 1 & 2 ==================== -->
  <section class="sheet page1" aria-label="Page 1: Overview, Hierarchy, and Command Reference Comparison">
    <header class="banner">
      <h1>Before &amp; After Manual Overhaul — DS18B20 Datasheet (22 pp. → 16 pp.)</h1>
      <span class="tag">Page 1 of 2 | Structural &amp; Typographic Audit</span>
    </header>

    <div class="pair-card">
      <h2 class="pair-title">Comparison 1 — Information Architecture, Typography &amp; Pinout Reference</h2>
      <div class="spread-grid">
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-before">Before · Legacy Rev. 042208 (p. 1)</span><span>Dense 2-Col · 0 Bookmarks</span></div>
          <img src="./assets/before-p01-overview.png" alt="Legacy DS18B20 datasheet page 1 showing cramped two-column layout and flat uppercase headings">
        </div>
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-after">After · Rebuilt Handbook (p. 3)</span><span>Numbered Ch. 1 · Callouts</span></div>
          <img src="./assets/after-p03-overview.png" alt="Rebuilt DS18B20 handbook page 3 showing numbered chapter heading, executive summary, pinout table, and red warning callout">
        </div>
      </div>
      <div class="annotations">
        <div class="note-item"><strong>[1] Hierarchy &amp; Navigation:</strong> Replaced flat ALL-CAPS headings and zero bookmarks with an 8-chapter numbered hierarchy, clickable TOC, and 29 nested PDF outline bookmarks.</div>
        <div class="note-item"><strong>[2] Pinout Diagram &amp; Table:</strong> Added a clean 3-package vector pinout diagram (TO-92 bottom view, 8-SO, 8-µSOP) paired with a unified shaded table and repeating headers.</div>
        <div class="note-item"><strong>[3] Surfaced Safety Guardrail:</strong> Elevated the buried "VDD must be grounded in parasite mode" rule into a high-contrast crimson <strong>WARNING</strong> box right beneath the pin table.</div>
      </div>
    </div>

    <div class="pair-card">
      <h2 class="pair-title">Comparison 2 — Protocol Command Tables &amp; Multidrop Bus Warnings</h2>
      <div class="spread-grid">
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-before">Before · Legacy Rev. 042208 (p. 12)</span><span>Cramped Notes · Typo</span></div>
          <img src="./assets/before-p12-commands.png" alt="Legacy DS18B20 page 12 showing cramped function command table with ACTIVITYAFTER header typo and buried footnotes">
        </div>
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-after">After · Rebuilt Handbook (p. 9)</span><span>Scannable Tables · Alerts</span></div>
          <img src="./assets/after-p09-commands.png" alt="Rebuilt DS18B20 handbook page 9 showing clean ROM Command and Function Command tables with multidrop collision warning">
        </div>
      </div>
      <div class="annotations">
        <div class="note-item"><strong>[4] Inline Constraints:</strong> Replaced footnote indirection (<code>Note 1 / 2 / 3</code>) with a dedicated <strong>Key Constraints</strong> column directly beside each hex command code.</div>
        <div class="note-item"><strong>[5] Multidrop Collision Callout:</strong> Pulled the Read ROM / Skip ROM collision trap out of Page 11 prose into a dedicated red warning box before Function Commands.</div>
        <div class="note-item"><strong>[6] Source Errata Fixed:</strong> Corrected legacy typos (<code>ACTIVITYAFTER</code>, <code>resister</code>, <code>desciption</code>, and zero-indexed <code>byte 8</code> vs. <code>byte 9</code> CRC).</div>
      </div>
    </div>

    <footer class="sheet-footer">
      <span>DS18B20 Hardware Datasheet Overhaul · Technical Writing Portfolio</span>
      <span>Source: Maxim DS18B20 Datasheet Rev. 042208 (22 pages)</span>
    </footer>
  </section>

  <!-- ==================== PAGE 2: SPREAD 3 & SCORECARD ==================== -->
  <section class="sheet page2" aria-label="Page 2: Electrical Tables and Quantified Readability Scorecard">
    <header class="banner">
      <h1>Before &amp; After Manual Overhaul — Electrical Tables &amp; Editorial Scorecard</h1>
      <span class="tag">Page 2 of 2 | Tables, Packaging &amp; QA Proof</span>
    </header>

    <div class="pair-card">
      <h2 class="pair-title">Comparison 3 — Absolute Maximum Ratings &amp; DC Electrical Characteristics</h2>
      <div class="spread-grid">
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-before">Before · Legacy Rev. 042208 (p. 19)</span><span>Leader Dots · 11 Footnotes</span></div>
          <img src="./assets/before-p19-electrical.png" alt="Legacy DS18B20 page 19 showing dot-leader maximum ratings and dense unshaded DC electrical table with 11 footnotes">
        </div>
        <div class="shot-box">
          <div class="shot-head"><span class="pill pill-after">After · Rebuilt Handbook (p. 14)</span><span>Zebra Tables · Repeat Headers</span></div>
          <img src="./assets/after-p14-electrical.png" alt="Rebuilt DS18B20 handbook page 14 showing clean Absolute Maximum Ratings table, Stress Ratings warning, and shaded DC Electrical table">
        </div>
      </div>
      <div class="annotations">
        <div class="note-item"><strong>[7] Dot-Leader Elimination:</strong> Replaced brittle typewriter dot-leaders in Absolute Maximum Ratings with a clean 2-column table and explicit <strong>Stress Ratings Only</strong> warning box.</div>
        <div class="note-item"><strong>[8] Zebra Striping &amp; Alignment:</strong> Added subtle row striping, generous cell padding, and explicit <code>—</code> placeholders for blank Min/Typ/Max cells to eliminate horizontal misreads.</div>
        <div class="note-item"><strong>[9] Zero Clipped Tables / Orphans:</strong> Enforced <code>thead { display: table-header-group }</code>, <code>tr { break-inside: avoid }</code>, and Word <code>keep_with_next</code> + <code>tblHeader</code> across all exports.</div>
      </div>
    </div>

    <div class="pair-card">
      <h2 class="pair-title">Quantified Overhaul Scorecard — Legacy PDF vs. Rebuilt Handbook</h2>
      <div class="table-scroll">
      <table class="scorecard">
        <thead>
          <tr>
            <th style="width: 24%;">Dimension</th>
            <th style="width: 34%;">Before (Legacy Rev. 042208)</th>
            <th style="width: 42%;">After (Rebuilt DOCX + Bookmarked PDF)</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Navigation &amp; Bookmarks</strong></td>
            <td>0 PDF outline bookmarks; no Table of Contents across 22 pages.</td>
            <td><strong>29 nested PDF bookmarks</strong>, clickable HTML/PDF TOC, and live Word <code>TOC</code> field with <code>updateFields=true</code>.</td>
          </tr>
          <tr>
            <td><strong>Information Architecture</strong></td>
            <td>19 flat ALL-CAPS unnumbered headings mixed across single &amp; dual columns.</td>
            <td><strong>8 numbered chapters + 19 subsections</strong> grouped logically from Overview → Power → Registers → Protocol → Specs.</td>
          </tr>
          <tr>
            <td><strong>Safety &amp; Pitfall Visibility</strong></td>
            <td>7 high-impact operational traps buried inside prose paragraphs &amp; footnotes.</td>
            <td><strong>7 color-coded Callout Boxes</strong> (WARNING, CAUTION, IMPORTANT, TIP) placed directly at the point of use.</td>
          </tr>
          <tr>
            <td><strong>Editable &amp; Print Deliverables</strong></td>
            <td>Locked legacy PDF only; cramped unpadded tables with split headers.</td>
            <td>Single-sourced <strong>editable <code>.docx</code></strong> (Word styles, running <code>PAGE/NUMPAGES</code>, <code>cantSplit</code>) + matching <strong>16-page bookmarked PDF</strong>.</td>
          </tr>
          <tr>
            <td><strong>Technical Accuracy &amp; Errata</strong></td>
            <td>Contains typos (<code>ACTIVITYAFTER</code>, <code>resister</code>, <code>desciption</code>) and ambiguous <code>byte 9</code> CRC phrasing.</td>
            <td>100% of electrical, timing, register, and hex command values preserved verbatim; 4 legacy text errata corrected and logged.</td>
          </tr>
        </tbody>
      </table>
      </div>
    </div>

    <footer class="sheet-footer">
      <span>Prepared by Armen Vardanyan · Technical Writing Portfolio</span>
      <span>Verified zero clipped tables &amp; zero orphan headings across DOCX and PDF</span>
    </footer>
  </section>
</body>
</html>
"""
    SHOWCASE_HTML.write_text(html, encoding="utf-8")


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


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Render 3 matched Before/After cropped high-resolution pairs
    render_crop(BEFORE_PDF, 0, (0.04, 0.04, 0.96, 0.72), ASSETS_DIR / "before-p01-overview.png")
    render_crop(AFTER_PDF, 2, (0.04, 0.05, 0.96, 0.85), ASSETS_DIR / "after-p03-overview.png")

    render_crop(BEFORE_PDF, 11, (0.04, 0.39, 0.96, 0.96), ASSETS_DIR / "before-p12-commands.png")
    render_crop(AFTER_PDF, 8, (0.04, 0.16, 0.96, 0.92), ASSETS_DIR / "after-p09-commands.png")

    render_crop(BEFORE_PDF, 18, (0.04, 0.06, 0.96, 0.78), ASSETS_DIR / "before-p19-electrical.png")
    render_crop(AFTER_PDF, 13, (0.04, 0.06, 0.96, 0.92), ASSETS_DIR / "after-p14-electrical.png")

    write_showcase_html_css()

    browser = find_browser()
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={SHOWCASE_PDF}",
        SHOWCASE_HTML.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not SHOWCASE_PDF.exists():
        raise RuntimeError(f"Failed compiling comparison showcase PDF: {res.stderr.strip()}")

    doc = pymupdf.open(str(SHOWCASE_PDF))
    pages = len(doc)
    doc.close()
    print(f"PASS: Compiled {SHOWCASE_PDF.relative_to(ROOT)} ({SHOWCASE_PDF.stat().st_size:,} bytes, {pages} pages)")
    if pages != 2:
        raise RuntimeError(f"Expected exact 2-page comparison showcase PDF, got {pages} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
