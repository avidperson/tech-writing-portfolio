# Enterprise Compliance SOP Playbook — Technical Documentation Review, Approval, and Release (`SOP-DOC-001`)

## Case Study

### Project Goal & Audience
Engineering teams, technical writers, and compliance auditors need a repeatable, audit-ready procedure governing how technical documentation moves from draft to production. This playbook delivers an enterprise Standard Operating Procedure (`SOP-DOC-001 v2.0`) aligned with ISO 9001:2015 Clause 7.5 and SOC 2 CC8.1 change-management controls.

### Scope & Ownership
Authored a controlled 10-page SOP covering Document Control, Purpose & Scope, Definitions, a RACI matrix, six numbered quality gates (`G0`–`G5`), exception and rollback rules, KPIs, and Revision History; designed an original 1-page SVG lifecycle flowchart; built a companion 1-page Pre-Release QA Checklist; and automated layout QA.

### Tools & Workflow
Stored SOP content in a single Python source (`scripts/sop_data.py`), exported editable `.docx` deliverables via `python-docx`, rendered the vector SVG flowchart and bookmarked PDFs via HTML/CSS, headless Chromium, and `pypdf`, and validated structure with `PyMuPDF` and `lxml`.

### Key Editorial Decisions
Enforced single-Accountable (`A`) RACI rows, mandated Segregation of Duties between authors and approvers, separated emergency 48-hour retroactive hotfix paths visually on the flowchart, and delivered the QA checklist in Markdown, DOCX, and 1-page PDF formats.

### Deliverable Links
[SOP PDF (10 pp.)](deliverables/SOP-DOC-001-review-approval-release.pdf), [SOP Editable DOCX](deliverables/SOP-DOC-001-review-approval-release.docx), [1-Page Flowchart SVG](diagrams/doc-release-lifecycle-flowchart.svg), and [1-Page QA Checklist PDF](checklist/pre-release-qa-checklist.pdf).

---

## Lifecycle Flowchart Preview (`FIG-DOC-001`)

![SOP-DOC-001 End-to-End Documentation Review, Approval & Release Lifecycle Flowchart](diagrams/doc-release-lifecycle-flowchart.png)

---

## Playbook Components & Governance Highlights

| Deliverable | Document ID | Format(s) | Key Controls Included |
| --- | --- | --- | --- |
| **Controlled SOP** | `SOP-DOC-001 v2.0` | `.docx`, 10-page bookmarked `.pdf`, `.html` | Document Control block, Purpose & Scope, 11-term Controlled Vocabulary, 12-row RACI Matrix (strictly 1 `A`/row), Gates `G0`–`G5` with SLAs & exit evidence, Emergency Hotfix 48h retro-QA, 14-day formal waivers, 2-hour rollback procedure, Escalation Matrix, KPIs, Revision History & Sign-Off |
| **1-Page Process Flowchart** | `FIG-DOC-001` | `.svg`, `.png`, 1-page `.pdf` (also embedded as Appendix A) | 4 role swimlanes (`Author`, `Technical SME`, `Editorial & Compliance QA`, `Release Approver / Owner`), 6 numbered gates, 4 decision diamonds, 3 parallel rework loops, and the crimson Emergency Fast-Track branch |
| **1-Page Pre-Release QA Checklist** | `CHK-DOC-001 v2.0` | `.md`, `.docx`, 1-page `.pdf`, `.html` | 20 verifiable gate criteria (`A1`–`F2`), release metadata header, Formal Waiver strip, and Gate 2 / Gate 3 / Gate 4 approval sign-off block |

---

## Directory Structure

```text
07-compliance-sop-playbook/
├── deliverables/
│   ├── SOP-DOC-001-review-approval-release.docx   # Editable Word SOP (styles, TOC field, PAGE/NUMPAGES, embedded flowchart)
│   ├── SOP-DOC-001-review-approval-release.pdf    # 10-page bookmarked PDF (32 nested outlines, vector SVG Appendix A)
│   ├── sop.html                                   # Single-sourced semantic HTML5 SOP
│   └── sop.css                                    # Print stylesheet (@page running headers/footers, repeating thead)
├── diagrams/
│   ├── doc-release-lifecycle-flowchart.svg        # Original 1-page vector SVG lifecycle flowchart
│   ├── doc-release-lifecycle-flowchart.png        # High-resolution 3x PNG preview (embedded in DOCX & README)
│   └── doc-release-lifecycle-flowchart.pdf        # Standalone 1-page print-ready flowchart PDF
├── checklist/
│   ├── pre-release-qa-checklist.md                # Copy-pasteable Markdown PR template checklist
│   ├── pre-release-qa-checklist.docx              # Editable 1-page Word form checklist
│   ├── pre-release-qa-checklist.pdf               # Exact 1-page print-ready checklist PDF
│   ├── pre-release-qa-checklist.html              # Print-ready HTML checklist
│   └── styles.css                                 # Checklist print stylesheet
├── scripts/
│   ├── sop_data.py                                # Single-source SOP dataset & RACI table
│   ├── build_flowchart.py                         # Generates SVG, 1-page PDF, and high-DPI PNG
│   ├── build_sop.py                               # Builds editable DOCX, HTML/CSS, and 10-page bookmarked PDF
│   ├── build_checklist.py                         # Builds MD, DOCX, HTML, and 1-page PDF checklist
│   └── verify_sop.py                              # Automated QA verification suite
└── README.md
```

---

## Local Rebuild & Automated QA

Run from `07-compliance-sop-playbook/`:

```powershell
# 1. Create isolated virtual environment and install dependencies
python -m venv .venv
.\.venv\Scripts\pip.exe install python-docx pymupdf pypdf lxml

# 2. Build flowchart, SOP (DOCX + PDF), and 1-page Pre-Release QA Checklist
.\.venv\Scripts\python.exe scripts/build_flowchart.py
.\.venv\Scripts\python.exe scripts/build_sop.py
.\.venv\Scripts\python.exe scripts/build_checklist.py

# 3. Run full automated QA verification suite
.\.venv\Scripts\python.exe scripts/verify_sop.py
```
