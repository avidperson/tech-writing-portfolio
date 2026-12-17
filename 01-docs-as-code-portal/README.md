# Syncthing Operations & Administration Portal (`01-docs-as-code-portal/`)

## Case Study

### Project Goal & Audience
Build a structured Docs-as-Code product documentation portal for Syncthing serving multi-device workstation operators synchronizing folders across laptops and homelab NAS hosts, alongside Linux infrastructure engineers administering headless servers behind firewalls and SSH bastions.

### Scope & Ownership
Authored the complete portal from scratch inside `01-docs-as-code-portal/`: a persona-driven documentation plan, a one-page style guide with blank task and reference templates, nine verified Diátaxis pages, two original SVG diagrams, an HTML link/anchor validator, and a GitHub Actions Pages workflow.

### Tools & Workflow
Installed `mkdocs-material` inside an isolated Python `.venv`, compiled static output with `mkdocs build --strict`, audited all 542 internal links, `#anchor` fragments, and SVG `<title>`/`<desc>` elements using `scripts/check_links.py`, and verified every CLI flag, `config.xml` key, port, and UI label against `docs.syncthing.net`.

### Key Editorial Decisions
Mapped the nine pages cleanly across Diátaxis—separating BEP architecture explanation and a two-device quickstart from four task how-to guides and three reference/troubleshooting tables—and paired high-contrast SVG diagrams with structured companion tables for dark-mode and screen-reader parity.

### Deliverable Links
- Config & CI: [`mkdocs.yml`](./mkdocs.yml), [`deploy.yml`](./.github/workflows/deploy.yml)
- Governance: [`doc-plan.md`](./doc-plan.md), [`style-guide.md`](./style-guide.md)
- Docs & Diagrams: [`docs/index.md`](./docs/index.md), [`syncthing-architecture.svg`](./docs/assets/images/syncthing-architecture.svg), [`syncthing-sync-flow.svg`](./docs/assets/images/syncthing-sync-flow.svg)
- QA & Validation: [`check_links.py`](./scripts/check_links.py)

---

## Portal Content Inventory (9 Verified Pages)

| # | Diátaxis Type | Page Title | Source File |
| :-: | :--- | :--- | :--- |
| 1 | Explanation | System Architecture Overview *(embeds 2 original SVGs)* | [`docs/index.md`](./docs/index.md) |
| 2 | Tutorial | Quickstart: Pair & Sync Two Devices | [`docs/tutorials/quickstart.md`](./docs/tutorials/quickstart.md) |
| 3 | How-To Guide | Exclude Files with `.stignore` | [`docs/how-to/ignore-patterns.md`](./docs/how-to/ignore-patterns.md) |
| 4 | How-To Guide | Configure File Versioning | [`docs/how-to/file-versioning.md`](./docs/how-to/file-versioning.md) |
| 5 | How-To Guide | Enforce Folder Sync Modes | [`docs/how-to/folder-types.md`](./docs/how-to/folder-types.md) |
| 6 | How-To Guide | Tunnel Remote GUI Over SSH | [`docs/how-to/remote-gui-ssh.md`](./docs/how-to/remote-gui-ssh.md) |
| 7 | Reference | Configuration & Paths Reference | [`docs/reference/configuration.md`](./docs/reference/configuration.md) |
| 8 | Reference | CLI Commands & Flags Reference | [`docs/reference/cli.md`](./docs/reference/cli.md) |
| 9 | Reference | Troubleshooting Matrix | [`docs/reference/troubleshooting.md`](./docs/reference/troubleshooting.md) |

---

## Local Build, Link Check & Live Preview

Run all commands from inside `01-docs-as-code-portal/`:

```powershell
# 1. Create virtual environment and install dependencies (if not already present)
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# 2. Build static HTML portal in strict mode (compiled output writes to ./site/)
.\.venv\Scripts\mkdocs build --strict

# 3. Validate all compiled HTML links, #anchors, SVG diagrams, and Markdown checks
.\.venv\Scripts\python scripts\check_links.py

# 4. Serve live hot-reloading preview at http://127.0.0.1:8000
.\.venv\Scripts\mkdocs serve
```
