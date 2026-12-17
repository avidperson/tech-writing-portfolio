"""Generate the original 1-page enterprise SVG process flowchart for SOP-DOC-001
and render a high-resolution PNG preview for DOCX embedding and visual QA.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pymupdf
from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = ROOT / "diagrams"
SVG_PATH = DIAGRAMS_DIR / "doc-release-lifecycle-flowchart.svg"
PNG_PATH = DIAGRAMS_DIR / "doc-release-lifecycle-flowchart.png"
FLOWCHART_PDF_PATH = DIAGRAMS_DIR / "doc-release-lifecycle-flowchart.pdf"


SVG_CONTENT = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1020" width="800" height="1020" role="img" aria-labelledby="title desc">
  <title id="title">SOP-DOC-001 Technical Documentation Review, Approval, and Release Flowchart</title>
  <desc id="desc">Four-swimlane enterprise workflow diagram illustrating Gate 0 Intake, Gate 1 Authoring, Gate 2 Technical SME Review, Gate 3 Editorial and Compliance QA, Gate 4 Release Approval, Gate 5 Publication and Archival, rework loops, and the Emergency Hotfix fast-track.</desc>

  <defs>
    <style>
      .font { font-family: "Segoe UI", "Inter", Arial, Helvetica, sans-serif; }
      .mono { font-family: Consolas, "Courier New", monospace; }
      .banner-title { font-size: 15.5px; font-weight: 700; fill: #ffffff; }
      .banner-sub { font-size: 10.5px; font-weight: 500; fill: #bae6fd; }
      .lane-head { font-size: 11px; font-weight: 700; fill: #ffffff; text-anchor: middle; }
      .gate-tag { font-size: 9.5px; font-weight: 700; fill: #0369a1; letter-spacing: 0.4px; }
      .gate-tag-green { font-size: 9.5px; font-weight: 700; fill: #15803d; letter-spacing: 0.4px; }
      .gate-tag-red { font-size: 9.5px; font-weight: 700; fill: #b91c1c; letter-spacing: 0.4px; }
      .gate-tag-amber { font-size: 9.5px; font-weight: 700; fill: #b45309; letter-spacing: 0.4px; }
      .box-title { font-size: 11.2px; font-weight: 700; fill: #0f172a; }
      .box-body { font-size: 9.4px; fill: #334155; }
      .box-sla { font-size: 8.6px; font-weight: 700; fill: #475569; }
      .diamond-text { font-size: 10px; font-weight: 700; fill: #78350f; text-anchor: middle; }
      .edge-label { font-size: 8.8px; font-weight: 700; fill: #0f2942; }
      .edge-yes { font-size: 8.8px; font-weight: 700; fill: #15803d; }
      .edge-no { font-size: 8.8px; font-weight: 700; fill: #b45309; }
      .edge-red { font-size: 8.8px; font-weight: 700; fill: #b91c1c; }
      .legend-title { font-size: 10px; font-weight: 700; fill: #0f2942; }
      .legend-text { font-size: 9.2px; fill: #334155; }
    </style>

    <marker id="arrow-navy" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#0f2942"/>
    </marker>
    <marker id="arrow-green" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#15803d"/>
    </marker>
    <marker id="arrow-amber" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#b45309"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#b91c1c"/>
    </marker>
    <filter id="card-shadow" x="-3%" y="-3%" width="106%" height="110%">
      <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>

  <!-- Canvas Background -->
  <rect x="0" y="0" width="800" height="1020" fill="#ffffff"/>

  <!-- Top Header Banner -->
  <rect x="20" y="16" width="760" height="58" rx="8" fill="#0f2942"/>
  <text x="36" y="40" class="font banner-title">Technical Documentation Review, Approval &amp; Release Lifecycle</text>
  <text x="36" y="60" class="font banner-sub">SOP-DOC-001 (v2.0)  ·  Controlled Process Gates (G0–G5), Rework Loops &amp; Emergency Fast-Track</text>
  <rect x="650" y="28" width="114" height="28" rx="5" fill="#0369a1"/>
  <text x="707" y="46" class="font mono" font-size="10.5" font-weight="700" fill="#ffffff" text-anchor="middle">CONTROLLED</text>

  <!-- Swimlane Backgrounds (y=120..904) -->
  <rect x="20" y="120" width="185" height="784" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="205" y="120" width="185" height="784" fill="#f0f9ff" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="390" y="120" width="185" height="784" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="575" y="120" width="205" height="784" fill="#f0fdf4" stroke="#cbd5e1" stroke-width="1"/>

  <!-- Swimlane Headers (y=84..120) -->
  <rect x="20" y="84" width="185" height="36" rx="4" fill="#1e3a5f"/>
  <text x="112.5" y="106" class="font lane-head">1. Author / Tech Writer</text>

  <rect x="205" y="84" width="185" height="36" rx="4" fill="#0369a1"/>
  <text x="297.5" y="106" class="font lane-head">2. Technical SME</text>

  <rect x="390" y="84" width="185" height="36" rx="4" fill="#1e3a5f"/>
  <text x="482.5" y="106" class="font lane-head">3. Editorial &amp; Compliance QA</text>

  <rect x="575" y="84" width="205" height="36" rx="4" fill="#15803d"/>
  <text x="677.5" y="106" class="font lane-head">4. Release Approver / Owner</text>

  <!-- ==================== GATE 0: INTAKE ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="34" y="136" width="157" height="68" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="34" y="136" width="157" height="19" rx="6" fill="#e0f2fe"/>
    <text x="44" y="149" class="font gate-tag">GATE 0 · INTAKE</text>
    <text x="44" y="167" class="font box-title">Scope &amp; Classification</text>
    <text x="44" y="181" class="font box-body">Log change ticket; classify</text>
    <text x="44" y="194" class="font box-body">Major / Minor / Patch impact</text>
  </g>

  <!-- Arrow G0 -> Decision 1 -->
  <line x1="112.5" y1="204" x2="112.5" y2="226" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <!-- ==================== DECISION 1: EMERGENCY HOTFIX? ==================== -->
  <polygon points="112.5,228 175,260 112.5,292 50,260" fill="#fef3c7" stroke="#b45309" stroke-width="1.8" filter="url(#card-shadow)"/>
  <text x="112.5" y="257" class="font diamond-text">Emergency</text>
  <text x="112.5" y="270" class="font diamond-text">Hotfix?</text>

  <!-- Standard Path: NO (down to Gate 1) -->
  <line x1="112.5" y1="292" x2="112.5" y2="322" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>
  <rect x="118" y="297" width="60" height="16" rx="3" fill="#ffffff" stroke="#cbd5e1" stroke-width="0.8"/>
  <text x="148" y="308.5" class="font edge-label" text-anchor="middle">NO · Std</text>

  <!-- Emergency Path: YES (dashed red straight across empty corridor y=260 to Col 4) -->
  <line x1="175" y1="260" x2="584" y2="260" stroke="#b91c1c" stroke-width="1.8" stroke-dasharray="6,4" marker-end="url(#arrow-red)"/>
  <rect x="292" y="244" width="192" height="18" rx="4" fill="#fef2f2" stroke="#fca5a5" stroke-width="1"/>
  <text x="388" y="256" class="font edge-red" text-anchor="middle">YES · Sev-1 / Security Hotfix Only</text>

  <!-- ==================== EXCEPTION BOX: EMERGENCY FAST-TRACK ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="588" y="222" width="164" height="76" rx="8" fill="#fef2f2" stroke="#b91c1c" stroke-width="1.8"/>
    <rect x="588" y="222" width="164" height="19" rx="6" fill="#fee2e2"/>
    <text x="598" y="235" class="font gate-tag-red">EXCEPTION · FAST-TRACK</text>
    <text x="598" y="253" class="font box-title">Emergency Release</text>
    <text x="598" y="267" class="font box-body">Dual Author + Approver OK;</text>
    <text x="598" y="280" class="font box-body">flag for 48h full retro-QA</text>
    <text x="598" y="292" class="font box-sla">SLA: &lt;= 4 Hours</text>
  </g>

  <!-- Dashed red line from Emergency Fast-Track along right gutter (x=767) down to G5 -->
  <path d="M 752 260 L 767 260 L 767 746 L 754 746" fill="none" stroke="#b91c1c" stroke-width="1.8" stroke-dasharray="6,4" marker-end="url(#arrow-red)"/>
  <rect x="758" y="316" width="18" height="288" rx="4" fill="#fef2f2" stroke="#fca5a5" stroke-width="1"/>
  <text x="767" y="460" class="font edge-red" text-anchor="middle" dominant-baseline="central" transform="rotate(90 767 460)">Fast-Track Publish · Mandatory 48h Retro-QA</text>

  <!-- ==================== GATE 1: AUTHORING & SELF-CHECK ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="34" y="324" width="157" height="76" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="34" y="324" width="157" height="19" rx="6" fill="#e0f2fe"/>
    <text x="44" y="337" class="font gate-tag">GATE 1 · AUTHORING</text>
    <text x="44" y="355" class="font box-title">Draft &amp; Self-Check</text>
    <text x="44" y="369" class="font box-body">Write in repo, verify steps,</text>
    <text x="44" y="382" class="font box-body">pass lint, build &amp; link CI</text>
    <text x="44" y="394" class="font box-sla">Exit: PR + Clean CI Log</text>
  </g>

  <!-- Arrow G1 -> G2 -->
  <line x1="191" y1="362" x2="216" y2="362" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <!-- ==================== GATE 2: TECHNICAL SME REVIEW ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="219" y="324" width="157" height="76" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="219" y="324" width="157" height="19" rx="6" fill="#e0f2fe"/>
    <text x="229" y="337" class="font gate-tag">GATE 2 · SME REVIEW</text>
    <text x="229" y="355" class="font box-title">Technical Verification</text>
    <text x="229" y="369" class="font box-body">Validate specs, CLI flags,</text>
    <text x="229" y="382" class="font box-body">APIs, schemas &amp; edge cases</text>
    <text x="229" y="394" class="font box-sla">SLA: 3 Business Days</text>
  </g>

  <!-- Arrow G2 -> Decision 2 -->
  <line x1="297.5" y1="400" x2="297.5" y2="424" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <!-- ==================== DECISION 2: SME APPROVED? ==================== -->
  <polygon points="297.5,426 361,458 297.5,490 234,458" fill="#fef3c7" stroke="#b45309" stroke-width="1.8" filter="url(#card-shadow)"/>
  <text x="297.5" y="455" class="font diamond-text">Technical</text>
  <text x="297.5" y="468" class="font diamond-text">Accurate?</text>

  <!-- Rework Loop 1 (SME NO -> G1) -->
  <path d="M 234 458 L 132 458 L 132 403" fill="none" stroke="#b45309" stroke-width="1.6" marker-end="url(#arrow-amber)"/>
  <rect x="137" y="440" width="90" height="16" rx="3" fill="#fffbeb" stroke="#fcd34d" stroke-width="0.9"/>
  <text x="182" y="451.5" class="font edge-no" text-anchor="middle">NO · Revise Draft</text>

  <!-- Arrow Decision 2 YES -> G3 -->
  <line x1="361" y1="458" x2="401" y2="458" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrow-green)"/>
  <rect x="366" y="438" width="28" height="15" rx="3" fill="#f0fdf4" stroke="#86efac" stroke-width="0.8"/>
  <text x="380" y="449" class="font edge-yes" text-anchor="middle">YES</text>

  <!-- ==================== GATE 3: EDITORIAL & COMPLIANCE QA ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="404" y="420" width="157" height="76" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.8"/>
    <rect x="404" y="420" width="157" height="19" rx="6" fill="#e0f2fe"/>
    <text x="414" y="433" class="font gate-tag">GATE 3 · QUALITY QA</text>
    <text x="414" y="451" class="font box-title">Editorial &amp; Compliance</text>
    <text x="414" y="465" class="font box-body">Style, terminology, a11y,</text>
    <text x="414" y="478" class="font box-body">security/legal &amp; QA list</text>
    <text x="414" y="490" class="font box-sla">SLA: 2 Business Days</text>
  </g>

  <!-- Arrow G3 -> Decision 3 -->
  <line x1="482.5" y1="496" x2="482.5" y2="520" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <!-- ==================== DECISION 3: QA & COMPLIANCE PASS? ==================== -->
  <polygon points="482.5,522 546,554 482.5,586 419,554" fill="#fef3c7" stroke="#b45309" stroke-width="1.8" filter="url(#card-shadow)"/>
  <text x="482.5" y="551" class="font diamond-text">QA &amp; Policy</text>
  <text x="482.5" y="564" class="font diamond-text">Passed?</text>

  <!-- Rework Loop 2 (QA NO -> G1 along x=90) -->
  <path d="M 419 554 L 90 554 L 90 403" fill="none" stroke="#b45309" stroke-width="1.6" marker-end="url(#arrow-amber)"/>
  <rect x="214" y="536" width="136" height="16" rx="3" fill="#fffbeb" stroke="#fcd34d" stroke-width="0.9"/>
  <text x="282" y="547.5" class="font edge-no" text-anchor="middle">NO · Fix Editorial / Policy</text>

  <!-- Arrow Decision 3 YES -> G4 -->
  <line x1="546" y1="554" x2="585" y2="554" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrow-green)"/>
  <rect x="551" y="534" width="28" height="15" rx="3" fill="#f0fdf4" stroke="#86efac" stroke-width="0.8"/>
  <text x="565" y="545" class="font edge-yes" text-anchor="middle">YES</text>

  <!-- ==================== GATE 4: FINAL RELEASE APPROVAL ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="588" y="516" width="164" height="76" rx="8" fill="#ffffff" stroke="#15803d" stroke-width="1.8"/>
    <rect x="588" y="516" width="164" height="19" rx="6" fill="#dcfce7"/>
    <text x="598" y="529" class="font gate-tag-green">GATE 4 · SIGN-OFF</text>
    <text x="598" y="547" class="font box-title">Final Release Approval</text>
    <text x="598" y="561" class="font box-body">Audit Pre-Release Checklist,</text>
    <text x="598" y="574" class="font box-body">verify SME+QA &amp; sign off</text>
    <text x="598" y="586" class="font box-sla">SLA: 1 Business Day</text>
  </g>

  <!-- Arrow G4 -> Decision 4 -->
  <line x1="670" y1="592" x2="670" y2="616" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <!-- ==================== DECISION 4: SIGN-OFF GRANTED? ==================== -->
  <polygon points="670,618 736,650 670,682 604,650" fill="#fef3c7" stroke="#b45309" stroke-width="1.8" filter="url(#card-shadow)"/>
  <text x="670" y="647" class="font diamond-text">Approval</text>
  <text x="670" y="660" class="font diamond-text">Granted?</text>

  <!-- Hold / Escalation Path (Decision 4 NO -> Col 3 Hold Box) -->
  <line x1="604" y1="650" x2="564" y2="650" stroke="#b91c1c" stroke-width="1.6" marker-end="url(#arrow-red)"/>
  <rect x="568" y="631" width="28" height="15" rx="3" fill="#fef2f2" stroke="#fca5a5" stroke-width="0.8"/>
  <text x="582" y="642" class="font edge-red" text-anchor="middle">NO</text>

  <g filter="url(#card-shadow)">
    <rect x="404" y="616" width="157" height="68" rx="8" fill="#fffbeb" stroke="#b45309" stroke-width="1.6"/>
    <rect x="404" y="616" width="157" height="19" rx="6" fill="#fef3c7"/>
    <text x="414" y="629" class="font gate-tag-amber">HOLD · ESCALATION</text>
    <text x="414" y="647" class="font box-title">Block / Waiver Review</text>
    <text x="414" y="661" class="font box-body">Log defect or formal waiver;</text>
    <text x="414" y="674" class="font box-body">route back to Gate 1</text>
  </g>

  <!-- Rework Loop 3 (Hold -> G1 along x=50) -->
  <path d="M 404 650 L 50 650 L 50 403" fill="none" stroke="#b45309" stroke-width="1.5" stroke-dasharray="5,3" marker-end="url(#arrow-amber)"/>
  <rect x="174" y="632" width="166" height="16" rx="3" fill="#fffbeb" stroke="#fcd34d" stroke-width="0.9"/>
  <text x="257" y="643.5" class="font edge-no" text-anchor="middle">Return to Author w/ Defect Log</text>

  <!-- Arrow Decision 4 YES -> G5 -->
  <line x1="670" y1="682" x2="670" y2="707" stroke="#15803d" stroke-width="2" marker-end="url(#arrow-green)"/>
  <rect x="676" y="685" width="60" height="16" rx="3" fill="#f0fdf4" stroke="#86efac" stroke-width="0.9"/>
  <text x="706" y="696.5" class="font edge-yes" text-anchor="middle">YES · OK</text>

  <!-- ==================== GATE 5: PUBLISH & ARCHIVE ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="588" y="710" width="164" height="72" rx="8" fill="#f0fdf4" stroke="#15803d" stroke-width="2"/>
    <rect x="588" y="710" width="164" height="19" rx="6" fill="#bbf7d0"/>
    <text x="598" y="723" class="font gate-tag-green">GATE 5 · RELEASE</text>
    <text x="598" y="741" class="font box-title">Publish &amp; Archive</text>
    <text x="598" y="755" class="font box-body">Tag release, deploy live docs,</text>
    <text x="598" y="768" class="font box-body">store immutable audit record</text>
  </g>

  <!-- Connector from G5 down & left to Post-Release Bar -->
  <path d="M 670 782 L 670 801 L 204 801 L 204 817" fill="none" stroke="#15803d" stroke-width="1.8" marker-end="url(#arrow-green)"/>

  <!-- ==================== POST-RELEASE & CONTINUOUS GOVERNANCE ==================== -->
  <g filter="url(#card-shadow)">
    <rect x="34" y="820" width="342" height="68" rx="8" fill="#ffffff" stroke="#0369a1" stroke-width="1.6"/>
    <rect x="34" y="820" width="342" height="19" rx="6" fill="#e0f2fe"/>
    <text x="44" y="833" class="font gate-tag">POST-RELEASE VERIFICATION (WITHIN 24 HOURS)</text>
    <text x="44" y="851" class="font box-title">Live Smoke Test &amp; Stakeholder Notice</text>
    <text x="44" y="866" class="font box-body">Confirm live URLs, PDF bookmarks, search index &amp; publish changelog.</text>
    <text x="44" y="879" class="font box-body">Trigger immediate rollback if critical defect or broken artifact found.</text>
  </g>

  <line x1="376" y1="854" x2="401" y2="854" stroke="#0f2942" stroke-width="1.8" marker-end="url(#arrow-navy)"/>

  <g filter="url(#card-shadow)">
    <rect x="404" y="820" width="348" height="68" rx="8" fill="#ffffff" stroke="#15803d" stroke-width="1.6"/>
    <rect x="404" y="820" width="348" height="19" rx="6" fill="#dcfce7"/>
    <text x="414" y="833" class="font gate-tag-green">LIFECYCLE GOVERNANCE &amp; RETENTION</text>
    <text x="414" y="851" class="font box-title">Annual Review Cycle &amp; Obsolete Control</text>
    <text x="414" y="866" class="font box-body">Schedule 12-month review; archive prior revisions for &gt;= 3 years.</text>
    <text x="414" y="879" class="font box-body">Watermark withdrawn PDFs OBSOLETE and remove from active portals.</text>
  </g>

  <!-- ==================== LEGEND & SLA FOOTER ==================== -->
  <rect x="20" y="918" width="760" height="84" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
  <text x="36" y="938" class="font legend-title">Legend &amp; Service-Level Summary</text>

  <!-- Swatch 1 -->
  <rect x="36" y="948" width="16" height="12" rx="3" fill="#e0f2fe" stroke="#0369a1" stroke-width="1.4"/>
  <text x="58" y="958" class="font legend-text">Standard Quality Gate (G0–G3)</text>

  <!-- Swatch 2 -->
  <polygon points="234,947 244,954 234,961 224,954" fill="#fef3c7" stroke="#b45309" stroke-width="1.4"/>
  <text x="252" y="958" class="font legend-text">Mandatory Gate Decision</text>

  <!-- Swatch 3 -->
  <rect x="412" y="948" width="16" height="12" rx="3" fill="#dcfce7" stroke="#15803d" stroke-width="1.4"/>
  <text x="434" y="958" class="font legend-text">Controlled Approval / Release (G4–G5)</text>

  <!-- Swatch 4 -->
  <rect x="634" y="948" width="16" height="12" rx="3" fill="#fee2e2" stroke="#b91c1c" stroke-width="1.4"/>
  <text x="656" y="958" class="font legend-text">Emergency Fast-Track</text>

  <!-- Line Legend + SLA -->
  <line x1="36" y1="981" x2="66" y2="981" stroke="#b45309" stroke-width="1.6" marker-end="url(#arrow-amber)"/>
  <text x="74" y="984.5" class="font legend-text">Rework / Defect Return Loop</text>

  <line x1="234" y1="981" x2="264" y2="981" stroke="#b91c1c" stroke-width="1.6" stroke-dasharray="5,3" marker-end="url(#arrow-red)"/>
  <text x="272" y="984.5" class="font legend-text">Exception / Fast-Track Route</text>

  <text x="764" y="984.5" class="font mono" font-size="9" font-weight="700" fill="#0f2942" text-anchor="end">Standard SLA: &lt;= 8 Bus. Days  |  Hotfix Retro-QA: &lt;= 48h</text>
</svg>
"""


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


def main() -> int:
    DIAGRAMS_DIR.mkdir(parents=True, exist_ok=True)
    SVG_PATH.write_text(SVG_CONTENT, encoding="utf-8")

    # Validate well-formed SVG XML
    etree.fromstring(SVG_PATH.read_bytes())
    print(f"PASS: Wrote valid SVG {SVG_PATH.relative_to(ROOT)} ({SVG_PATH.stat().st_size:,} bytes)")

    # Render standalone 1-page PDF of the flowchart via headless Chrome for crisp font rendering
    wrapper_html = DIAGRAMS_DIR / "_render_flowchart.html"
    wrapper_html.write_text(
        f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  @page {{ size: letter portrait; margin: 0.3in; }}
  html, body {{ margin: 0; padding: 0; background: #ffffff; }}
  img {{ display: block; width: 100%; height: auto; max-height: 10.3in; object-fit: contain; }}
</style>
</head>
<body><img src="./{SVG_PATH.name}" alt="SOP Flowchart"></body>
</html>""",
        encoding="utf-8",
    )

    browser = find_browser()
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={FLOWCHART_PDF_PATH}",
        wrapper_html.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    wrapper_html.unlink(missing_ok=True)
    if res.returncode != 0 or not FLOWCHART_PDF_PATH.exists():
        raise RuntimeError(f"Failed rendering flowchart PDF: {res.stderr.strip()}")

    doc = pymupdf.open(str(FLOWCHART_PDF_PATH))
    if len(doc) != 1:
        doc.close()
        raise RuntimeError(f"Expected 1-page flowchart PDF, got {len(doc)} pages")
    page = doc[0]
    # Tight crop to SVG content area with crisp 3.0x zoom for high-DPI PNG
    r = page.rect
    clip = pymupdf.Rect(r.x0 + 18, r.y0 + 18, r.x1 - 18, r.y1 - 18)
    pix = page.get_pixmap(matrix=pymupdf.Matrix(3.0, 3.0), clip=clip, alpha=False)
    pix.save(str(PNG_PATH))
    doc.close()
    print(
        f"PASS: Rendered {FLOWCHART_PDF_PATH.relative_to(ROOT)} (1 page) and "
        f"{PNG_PATH.relative_to(ROOT)} ({pix.width}x{pix.height}, {PNG_PATH.stat().st_size:,} bytes)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
