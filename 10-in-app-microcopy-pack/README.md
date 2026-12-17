# Syncthing In-App Microcopy & Point-of-Need UI Help Pack

## Case Study

### Project Goal & Audience
Audit and rewrite high-friction UI strings in the Syncthing Web GUI (`127.0.0.1:8384`) so first-time desktop users and headless server administrators can pair devices, configure folders, and recover from sync errors without leaving the interface to search forums.

### Scope & Ownership
Verified verbatim English UI strings from Syncthing's upstream `lang-en.json` catalog; authored three annotated SVG screen mockups with 2× PNG previews (`[1]`–`[16]`), a 16-item Microcopy Matrix (10 tooltips/empty states and 6 three-part error-recovery messages), a 5-step first-run onboarding checklist, and a static HTML/PDF showcase package.

### Tools & Workflow
Hand-authored accessible SVG 1.1 mockups, GitHub-flavored Markdown, semantic HTML5, container-query CSS, vanilla JavaScript matrix filtering, headless Chromium 2× PNG/PDF compilation, and a Python QA script checking exact character budgets, links, and XML/HTML validity.

### Key Editorial Decisions
Replaced dead-end empty states with exact UI paths, enforced strict per-control character budgets, and restructured all six critical alerts into **What happened**, **Why**, and **Exact next action**—putting a mount-check guardrail before `.stfolder` recreation to prevent accidental cluster deletions.

### Deliverable Links
[Interactive HTML Showcase](./showcase/index.html) · [Compiled PDF Pack](./showcase/in-app-microcopy-pack.pdf) · [Microcopy Matrix](./microcopy-matrix.md) · [5-Step Onboarding Checklist](./onboarding-checklist.md)

---

## Annotated UI Screen Mockup Previews

### Screen 1: Empty States & Remote Device Pairing (`[1]`–`[5]`)
![Syncthing Web UI Mockup 1 — Empty States and Remote Device Pairing](./mockups/png/01-dashboard-empty-states.png)

### Screen 2: Edit Folder Modal Tooltips & Helper Copy (`[6]`–`[10]`)
![Syncthing Web UI Mockup 2 — Edit Folder Modal Tooltips](./mockups/png/02-edit-folder-tooltips.png)

### Screen 3: Actionable Error-Recovery Alerts & Destructive Dialogs (`[11]`–`[16]`)
![Syncthing Web UI Mockup 3 — Actionable Error-Recovery Alerts](./mockups/png/03-error-recovery-alerts.png)

---

## Repository Structure

```text
10-in-app-microcopy-pack/
├── README.md                          # Project overview, case study summary, and inline PNG previews
├── microcopy-matrix.md                # 16-item matrix (10 tooltips/empty states + 6 error-recovery items)
├── onboarding-checklist.md            # 5-step first-run Syncthing Web GUI onboarding checklist
├── mockups/
│   ├── svg/                           # 3 original annotated SVG mockups ([1]–[16])
│   └── png/                           # Visually inspected 2× high-DPI PNG previews
├── showcase/
│   ├── index.html                     # Filterable static HTML5 showcase embedding SVGs, matrix & checklist
│   ├── styles.css                     # Responsive screen + print PDF stylesheet
│   ├── app.js                         # Zero-dependency matrix category filter with ARIA live updates
│   └── in-app-microcopy-pack.pdf      # Compiled 6-page print-ready PDF package
└── scripts/
    ├── render_assets.py               # Renders 2× PNGs and compiles the showcase PDF via local Chromium
    └── verify_microcopy_pack.py       # Verifies SVGs, PNGs, PDF, exact character budgets, links & Case Study
```

---

## Local Preview & Rebuild

Run these commands from inside `10-in-app-microcopy-pack/`:

```powershell
# Preview the static HTML showcase (open http://127.0.0.1:8000/showcase/index.html)
python -m http.server 8000

# Re-render 2x PNG previews and recompile the PDF package
python scripts/render_assets.py

# Run automated verification (XML, PNG dimensions, PDF, exact char budgets, links, editorial)
python scripts/verify_microcopy_pack.py
```
