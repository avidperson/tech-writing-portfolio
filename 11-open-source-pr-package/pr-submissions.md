# Open-Source Documentation Pull Request Submissions

All three Pull Requests below are staged locally on dedicated feature branches inside `pr-1/`, `pr-2/`, and `pr-3/` with clean, minimal, locally verified diffs and exported UTF-8 patch archives in [`patches/`](./patches/). **None have been pushed or opened externally** pending human review.

| # | Target Repository | Issue Reference | Feature Branch | Modified File | Local Verification | Patch File |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| **PR 1** | [`syncthing/docs`](https://github.com/syncthing/docs) | [#1036](https://github.com/syncthing/docs/issues/1036) | `docs/recover-older-version-separate-folder` (`afaa368`) | `users/versioning.rst` (`+39`) | `sphinx-build -b html` (`PASS`) | [pr-1-syncthing-docs.patch](./patches/pr-1-syncthing-docs.patch) |
| **PR 2** | [`pallets/click`](https://github.com/pallets/click) | [#3927](https://github.com/pallets/click/issues/3927) | `docs/optional-arg-before-variadic` (`58ef2c8`) | `docs/arguments.md` (`+49`) | Live `CliRunner` parser checks (`PASS`) | [pr-2-pallets-click.patch](./patches/pr-2-pallets-click.patch) |
| **PR 3** | [`Textualize/rich`](https://github.com/Textualize/rich) | [#2842](https://github.com/Textualize/rich/issues/2842) | `docs/syntax-stylize-range` (`0b9937c`) | `docs/source/syntax.rst` (`+26`) | Live Python ANSI render + RST parse (`PASS`) | [pr-3-textualize-rich.patch](./patches/pr-3-textualize-rich.patch) |

---

## PR 1: `syncthing/docs`

- **Target Repository:** `syncthing/docs` (base branch: `main` @ `2637391`)
- **Local Clone & Branch:** `pr-1/` → `docs/recover-older-version-separate-folder` (`afaa368`)
- **Issue Reference:** `Fixes #1036` ([syncthing/docs#1036](https://github.com/syncthing/docs/issues/1036))
- **PR Title:** `docs(versioning): show how to recover an older copy to a separate folder`

### Maintainer-Ready PR Description

```markdown
### Summary

Adds a concise **Recovering Versioned Files** section to `users/versioning.rst` showing how to recover an older revision from `.stversions` into a separate, unsynced folder without modifying the current synced copy on either device.

Fixes #1036.

### What Changed

- Contrasts the Web GUI **Versions** in-place restore behavior with copying an archived revision out of `.stversions` to an external directory.
- Walks through the concrete Send Only → Receive Only (Staggered File Versioning) scenario requested in #1036 using the default `.stversions` directory and verified `~YYYYMMDD-HHMMSS` timestamp naming (noting Trash Can keeps original filenames without timestamps).
- Clarifies that copying to an unsynced path leaves the live file untouched on all devices and avoids creating **Local Additions** on Receive Only peers.

### Verification

- Verified `.stversions` filename tagging against `syncthing/syncthing` (`lib/versioner/util.go`).
- Built `users/versioning.rst` locally with `sphinx-build -b html` and confirmed clean HTML output with zero RST warnings in the modified file.
```

---

## PR 2: `pallets/click`

- **Target Repository:** `pallets/click` (base branch: `main` @ `656c391`)
- **Local Clone & Branch:** `pr-2/` → `docs/optional-arg-before-variadic` (`58ef2c8`)
- **Issue Reference:** `fixes #3927` ([pallets/click#3927](https://github.com/pallets/click/issues/3927))
- **PR Title:** `Document optional arguments before variadic arguments`

### Maintainer-Ready PR Description

```markdown
Documents Click's parsing rules for optional arguments placed before variadic (`nargs=-1`) arguments in `docs/arguments.md`, matching `src/click/core.py` and `tests/test_arguments.py`.

### Summary of Documentation Changes

- Explains why declaring an optional argument (`required=False` or with a `default`) before a **required** variadic argument (`nargs=-1, required=True`) raises `TypeError` due to ambiguous positional parsing, includes the exact error message, and recommends using a `click.Option` instead.
- Documents the allowed optional-before-optional-variadic pattern with runnable `.. click:example::` and `.. click:run::` blocks showing left-to-right positional assignment.
- Adds a warning admonition advising developers to use optional arguments before optional variadics sparingly because callers cannot omit the leading optional argument while supplying values to the variadic.

### Verification

- Verified both behaviors live against `src/click` using `CliRunner`: confirmed the exact `TypeError` string for optional-before-required-variadic and verified outputs for `[]`, `['kelvin']`, `['kelvin', 'paris', 'london']`, and `['paris']`.
- Docs-only change (no code behavior modified; `CHANGES.rst` entry omitted per Pallets docs-only convention, happy to add one if requested).

fixes #3927
```

---

## PR 3: `Textualize/rich`

- **Target Repository:** `Textualize/rich` (base branch: `main` @ `3a109cc`)
- **Local Clone & Branch:** `pr-3/` → `docs/syntax-stylize-range` (`0b9937c`)
- **Issue Reference:** `Closes #2842` ([Textualize/rich#2842](https://github.com/Textualize/rich/issues/2842))
- **PR Title:** `docs(syntax): document Syntax.stylize_range`
- **Pre-Submission Note:** Confirm maintainer (`@willmcgugan`) sign-off on `#2842` before opening externally.

### Maintainer-Ready PR Description (Following `.github/pull_request_template.md`)

```markdown
## Type of changes

- [ ] Bug fix
- [ ] New feature
- [x] Documentation / docstrings
- [ ] Tests
- [ ] Other

## Checklist

- [x] Docs-only edit; no Python source files changed (`black` / new unit tests not required).
- [ ] I've updated `CHANGELOG.md` and `CONTRIBUTORS.md` where appropriate.
- [x] I accept that @willmcgugan may be pedantic in the code review.

## Description

Adds a **Stylizing ranges** section to `docs/source/syntax.rst` documenting `Syntax.stylize_range`:

- Explains `(line, column)` `SyntaxPosition` coordinates (1-based line numbers, 0-based column indexes, exclusive `end` matching Python slicing) verified against `rich/syntax.py`.
- Demonstrates applying multiple stylized ranges and explains `style_before=True` for applying background highlights underneath existing syntax token styles.
- Verified the documented snippet live against `rich` (`Console.print(syntax)`) and confirmed `docs/source/syntax.rst` parses with zero reStructuredText warnings.

Closes #2842
```
