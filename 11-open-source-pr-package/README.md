# Open-Source Documentation Pull Request Package

## Case Study

### Project Goal & Audience
Demonstrate real-world open-source technical writing workflows by resolving three genuine, verifiable documentation gaps in active public GitHub repositories (`syncthing/docs`, `pallets/click`, and `Textualize/rich`) for maintainers, Python developers, and self-hosted system administrators.

### Scope & Ownership
Triaged open documentation issues via the GitHub API; cloned all three repositories locally (`pr-1/`, `pr-2/`, `pr-3/`) onto clean feature branches; verified every fix locally against upstream source code, Sphinx, or live Python execution; exported portable UTF-8 `.patch` files; drafted maintainer-ready PR descriptions; and built an accessible Markdown and HTML contributions showcase.

### Tools & Workflow
Git (`checkout -b`, `format-patch`), GitHub REST API issue triage, Sphinx (`sphinx-build`), Docutils, live Python verification (`click.testing.CliRunner`, `rich.console.Console`), semantic HTML5, container-query CSS, vanilla JavaScript filtering, and automated QA scripts.

### Key Editorial Decisions
Rejected issues with competing fixes or restrictive external PR policies (`cli/cli` `help wanted` gate); kept each diff surgical (26–49 lines in one file); matched each repo's native markup (reStructuredText vs. MyST Markdown); and verified every behavioral detail locally before drafting maintainer summaries.

### Deliverable Links
[PR Submission Drafts](./pr-submissions.md) · [Contributions Showcase (HTML)](./html/open-source-contributions.html) · [Contributions Ledger (MD)](./open-source-contributions.md) · [Patch Manifest](./patches/repos-manifest.json)

---

## Staged Pull Requests Overview

| Slot | Repository | Upstream Issue | Feature Branch (`HEAD`) | Modified File | Local Verification |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **`pr-1/`** | [`syncthing/docs`](https://github.com/syncthing/docs) | [#1036](https://github.com/syncthing/docs/issues/1036) | `docs/recover-older-version-separate-folder` (`afaa368`) | `users/versioning.rst` (`+39`) | `sphinx-build -b html` (`PASS`) |
| **`pr-2/`** | [`pallets/click`](https://github.com/pallets/click) | [#3927](https://github.com/pallets/click/issues/3927) | `docs/optional-arg-before-variadic` (`58ef2c8`) | `docs/arguments.md` (`+49`) | Live `CliRunner` parser tests (`PASS`) |
| **`pr-3/`** | [`Textualize/rich`](https://github.com/Textualize/rich) | [#2842](https://github.com/Textualize/rich/issues/2842) | `docs/syntax-stylize-range` (`0b9937c`) | `docs/source/syntax.rst` (`+26`) | Live Python ANSI render + RST check (`PASS`) |

---

## Repository Structure

```text
11-open-source-pr-package/
├── README.md                          # Project overview and case study summary
├── pr-submissions.md                  # Exact PR titles, issue refs, and maintainer-ready PR descriptions
├── open-source-contributions.md       # Portfolio contributions ledger ready for live merged PR URLs
├── html/
│   ├── open-source-contributions.html # Accessible static HTML portfolio showcase ready for live PR URLs
│   ├── styles.css                     # Light/dark-friendly responsive stylesheet with container-query table
│   └── app.js                         # Format filter controller with ARIA live status updates
├── patches/
│   ├── repos-manifest.json            # Structured metadata for all 3 staged PRs
│   ├── pr-1-syncthing-docs.patch      # Exported UTF-8 git format-patch for syncthing/docs#1036
│   ├── pr-2-pallets-click.patch       # Exported UTF-8 git format-patch for pallets/click#3927
│   └── pr-3-textualize-rich.patch     # Exported UTF-8 git format-patch for Textualize/rich#2842
├── pr-1/                              # Local clone of syncthing/docs (gitignored in parent portfolio repo)
├── pr-2/                              # Local clone of pallets/click (gitignored in parent portfolio repo)
├── pr-3/                              # Local clone of Textualize/rich (gitignored in parent portfolio repo)
└── scripts/
    └── verify_pr_package.py           # Automated QA verifier for branches, patches, links, HTML/JS & Case Study
```

---

## Local Review & Submission Commands

Run from inside `11-open-source-pr-package/`:

```powershell
# Preview the static HTML contributions showcase (open http://127.0.0.1:8000/html/open-source-contributions.html)
python -m http.server 8000

# Inspect any local feature branch diff before pushing to your GitHub fork
git -C pr-1 show --stat HEAD
git -C pr-2 show --stat HEAD
git -C pr-3 show --stat HEAD

# Run automated package verification
python scripts/verify_pr_package.py
```
