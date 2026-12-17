# Syncthing Software Release Notes & User-Facing Changelog Series

## Case Study

### Project Goal & Audience
Translate raw open-source engineering commit logs and pull requests from three consecutive Syncthing releases (`v2.1.6`, `v2.1.7`, and `v2.2.0`) into clear, action-oriented release notes for desktop users, Linux/Windows administrators, and DevOps teams deciding when and how to upgrade.

### Scope & Ownership
Archived authentic GitHub REST API release payloads, commit comparisons, and pull request details in `raw-commits/`; authored three standalone Markdown editions, a consolidated `CHANGELOG.md`, a five-item Source-to-Draft editorial comparison table, and an accessible static HTML changelog showcase page.

### Tools & Workflow
Python (`urllib.request`, `json`) for reproducible GitHub API archiving and automated QA verification, GitHub-flavored Markdown, semantic HTML5, container-query CSS, vanilla JavaScript filtering, and local headless Chromium rendering checks.

### Key Editorial Decisions
Audited full commit comparisons and PR bodies rather than relying on auto-generated notes—surfacing an unlisted auto-accept fix (`a4a2da47`), elevating a terse buffer fix (`604b5e16`) into a top-of-release security advisory, and reclassifying `chore(protocol)` (`#10838`) into an operator compatibility notice.

### Deliverable Links
[Consolidated Changelog](./releases/CHANGELOG.md) · [HTML Showcase](./html/index.html) · [Source-to-Draft Audit](./source-to-draft-comparison.md) · [Raw Commits](./raw-commits/fetch-manifest.json)

---

## Series Coverage (`syncthing/syncthing`)

| Edition | Published | Raw Commits | Focus & Upgrade Guidance | Markdown Source |
| :--- | :--- | :---: | :--- | :--- |
| **`v2.2.0`** | 2026-12-08 | 24 | **Security fix** (cross-folder buffer isolation), `maxSize` versioning caps, `syncthing browse`/`serve` magic token login | [releases/v2.2.0.md](./releases/v2.2.0.md) |
| **`v2.1.7`** | 2026-10-21 | 14 | Incoming BEP `protovalidate` hardening, Receive-Only block reconciliation, SQLite GC/statement stability | [releases/v2.1.7.md](./releases/v2.1.7.md) |
| **`v2.1.6`** | 2026-10-06 | 13 | Faster index transmission, Web GUI contrast & ARIA labels, detached Windows 24H2 logging fix, introducer guard | [releases/v2.1.6.md](./releases/v2.1.6.md) |

---

## Repository Structure

```text
06-release-notes-series/
├── README.md                         # Project overview and case study summary
├── source-to-draft-comparison.md     # 5-PR engineering-to-customer editorial comparison table
├── raw-commits/                      # Archived GitHub API release JSON, commit logs, and PR details
│   ├── fetch-manifest.json
│   ├── featured-prs.json
│   ├── v2.1.6-{release.json,commits.json,commits.txt}
│   ├── v2.1.7-{release.json,commits.json,commits.txt}
│   └── v2.2.0-{release.json,commits.json,commits.txt}
├── releases/                         # Customer-facing Markdown release note editions
│   ├── CHANGELOG.md
│   ├── v2.2.0.md
│   ├── v2.1.7.md
│   └── v2.1.6.md
├── html/                             # Filterable static HTML changelog showcase page
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── scripts/                          # Reproducible GitHub archiver and automated QA suite
    ├── fetch_releases.py
    └── verify_release_notes.py
```

---

## Local Preview & Verification

Run the commands below from inside `06-release-notes-series/`:

```powershell
# Preview the static HTML changelog showcase locally (open http://127.0.0.1:8000/html/index.html)
python -m http.server 8000

# Run full citation, link, HTML/JS, and editorial verification
python scripts/verify_release_notes.py

# Re-fetch raw GitHub API archives (optional; requires internet access)
python scripts/fetch_releases.py
```
