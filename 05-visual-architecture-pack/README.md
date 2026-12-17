# Visual Architecture & Quick-Start Reference Pack (`05-visual-architecture-pack/`)

## Case Study

### Project Goal & Audience
Provide solutions architects, enterprise security reviewers, and Linux/workstation operators with a scannable, print-ready visual documentation pack explaining Syncthing's decentralized peer-to-peer architecture, block synchronization lifecycle, and safe conflict triage without wading through multi-page prose manuals.

### Scope & Ownership
Designed and hand-authored three original accessible SVG vector diagrams with numbered callouts (`01-system-architecture.svg`, `02-sync-discovery-pipeline.svg`, `03-conflict-decision-tree.svg`), rendered and visually inspected 2× PNG previews, engineered a print-ready two-page Quick-Start Reference Card PDF, and authored an editorial rationale explaining why each diagram replaces prose.

### Tools & Workflow
Authored clean SVG vector markup with semantic `<title>` and `<desc>` metadata, automated 2× PNG preview rendering and exact two-page Letter PDF compilation via headless Chromium (`scripts/render_assets.py`), inspected every rendered PNG and PDF page visually, and validated XML, PNG, PDF page count, and link integrity (`scripts/verify_pack.py`).

### Key Editorial Decisions
Standardized a five-color semantic palette paired with monochrome-safe stroke styles and numbered callouts (`[1]`–`[6]`), isolated control/relay planes from direct BEP tunnels spatially, and structured conflict triage as a four-branch decision tree that gates destructive actions behind visual safety checks.

### Deliverable Links
- Vector SVGs: [`01-system-architecture.svg`](./diagrams/svg/01-system-architecture.svg), [`02-sync-discovery-pipeline.svg`](./diagrams/svg/02-sync-discovery-pipeline.svg), [`03-conflict-decision-tree.svg`](./diagrams/svg/03-conflict-decision-tree.svg)
- Quick-Start Card (2-Page PDF & HTML): [`quick-start-reference-card.pdf`](./reference-card/quick-start-reference-card.pdf), [`quick-start-reference-card.html`](./reference-card/quick-start-reference-card.html)
- Design Rationale: [`visual-rationale.md`](./visual-rationale.md)

---

## Visual Diagram Previews

### 1. System Architecture Overview
![Syncthing Decentralized Peer-to-Peer System Architecture](./diagrams/png/01-system-architecture.png)

### 2. File Sync & Peer Discovery Pipeline
![Syncthing File Sync and Discovery Pipeline](./diagrams/png/02-sync-discovery-pipeline.png)

### 3. Sync Conflict & Folder Error Troubleshooting Decision Tree
![Syncthing Sync Conflict Troubleshooting Decision Tree](./diagrams/png/03-conflict-decision-tree.png)

---

## Local Rebuild & Verification

Run all commands from inside `05-visual-architecture-pack/`:

```powershell
cd 05-visual-architecture-pack

# Render 2x PNG previews of all 3 SVGs and compile the 2-page Reference Card PDF
python scripts/render_assets.py

# Verify SVG XML/a11y, PNG dimensions, exact 2-page PDF structure, links, and Case Study word count
python scripts/verify_pack.py
```
