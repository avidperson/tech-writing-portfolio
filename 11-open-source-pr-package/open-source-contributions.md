# Open-Source Documentation Contributions

**Author:** Armen Vardanyan — Technical Writer (Structured Documentation, APIs, CLI & Developer Guides)

This portfolio ledger tracks open-source documentation Pull Requests prepared against active public GitHub repositories. Each contribution targets a real, verifiable open issue, adheres to the upstream repository's `CONTRIBUTING` and markup conventions, and includes local build or runtime verification before external submission.

## Contributions Summary

| Project | Ecosystem & Markup | Target Issue | Status | Live PR Link | Diff Archive |
| :--- | :--- | :--- | :---: | :--- | :--- |
| [**`syncthing/docs`**](https://github.com/syncthing/docs) | Go / Sphinx (reStructuredText) | [#1036 — Recover older file to separate folder](https://github.com/syncthing/docs/issues/1036) | `Staged Locally` | *Pending review & push* | [pr-1-syncthing-docs.patch](./patches/pr-1-syncthing-docs.patch) |
| [**`pallets/click`**](https://github.com/pallets/click) | Python / MyST Markdown (Sphinx) | [#3927 — Optional arg before variadics](https://github.com/pallets/click/issues/3927) | `Staged Locally` | *Pending review & push* | [pr-2-pallets-click.patch](./patches/pr-2-pallets-click.patch) |
| [**`Textualize/rich`**](https://github.com/Textualize/rich) | Python / Sphinx (reStructuredText) | [#2842 — Document `Syntax.stylize_range`](https://github.com/Textualize/rich/issues/2842) | `Staged Locally` | *Pending review & push* | [pr-3-textualize-rich.patch](./patches/pr-3-textualize-rich.patch) |

> **Updating to Live Merged PRs:** Once each branch in `pr-1/`, `pr-2/`, or `pr-3/` is pushed to your fork and opened on GitHub, replace *Pending review & push* with the live Pull Request URL and update `live_pr_url` and `status` in [`patches/repos-manifest.json`](./patches/repos-manifest.json) and [`html/open-source-contributions.html`](./html/open-source-contributions.html).

---

## Detailed Contribution Breakdown

### 1. `syncthing/docs` — Non-Destructive File Version Recovery (`#1036`)

- **Problem:** The File Versioning manual (`users/versioning.rst`) explained retention strategies and XML parameters but lacked a walkthrough for recovering an older revision into a separate, unsynced folder without overwriting the live synced copy across Send Only / Receive Only peers.
- **Documentation Fix:** Added a **Recovering Versioned Files** section contrasting in-place Web GUI **Versions** restoration with copying directly out of `.stversions` (`~YYYYMMDD-HHMMSS` naming for Simple/Staggered vs. untagged Trash Can files) to an external recovery path (`+39` lines in `users/versioning.rst`).
- **Verification:** Cross-checked filename tagging against `syncthing/syncthing` (`lib/versioner/util.go`) and compiled `users/versioning.rst` locally via `sphinx-build -b html` (`PASS`, zero RST warnings).
- **Artifacts:** [PR Submission Draft](./pr-submissions.md#pr-1-syncthingdocs) · [Unified Patch](./patches/pr-1-syncthing-docs.patch)

### 2. `pallets/click` — Optional Arguments Before Variadic Arguments (`#3927`)

- **Problem:** Click's `docs/arguments.md` introduced variadic arguments (`nargs=-1`) without documenting why optional arguments before *required* variadics raise `TypeError` or warning why optional arguments before *optional* variadics should be used sparingly.
- **Documentation Fix:** Added an **Optional Arguments Before Variadic Arguments** subsection in `docs/arguments.md` (`+49` lines) matching Pallets' MyST Markdown + `.. click:example::` / `.. click:run::` syntax, showing the exact `TypeError` message, runnable greedy-parsing examples, and a warning admonition recommending `click.Option` instead.
- **Verification:** Executed Python `CliRunner` tests directly against `pr-2/src/click`, confirming the exact `TypeError` string (`Parsing optional argument 'unit' before required variadic argument 'cities' is ambiguous. Use an option instead.`) and all four runtime invocations.
- **Artifacts:** [PR Submission Draft](./pr-submissions.md#pr-2-palletsclick) · [Unified Patch](./patches/pr-2-pallets-click.patch)

### 3. `Textualize/rich` — Documenting `Syntax.stylize_range` (`#2842`)

- **Problem:** `Syntax.stylize_range` existed in `rich/syntax.py` with unit tests, but the user guide (`docs/source/syntax.rst`) omitted any explanation of `(line, column)` coordinate indexing or `style_before=True`.
- **Documentation Fix:** Added a **Stylizing ranges** section to `docs/source/syntax.rst` (`+26` lines) documenting 1-based line numbers, 0-based column indexes, exclusive `end` slice semantics, stacked range styling, and `style_before=True` with a verified runnable snippet.
- **Verification:** Executed the exact documented snippet live against `pr-3/rich` (`1,465` bytes of truecolor ANSI output) and parsed `docs/source/syntax.rst` via `docutils` with zero RST warnings.
- **Artifacts:** [PR Submission Draft](./pr-submissions.md#pr-3-textualizerich) · [Unified Patch](./patches/pr-3-textualize-rich.patch)
