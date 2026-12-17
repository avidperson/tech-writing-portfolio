# Exclude Files with `.stignore`

Create a local `.stignore` pattern file at the root of a shared folder to exclude build artifacts, virtual environments, temporary swap files, and OS metadata from scanning and synchronization.

!!! note "Local-Only Scope"
    Syncthing **never** synchronizes the `.stignore` file itself across devices. Each peer evaluates its own local `.stignore` rules independently, though you can share a common rule file across peers using the `#include` directive.

## Prerequisites

- An active synchronized folder configured in Syncthing with status `Up to Date` or `Idle`.
- Write access to the folder root on disk or administrative access to the Syncthing Web GUI (`http://127.0.0.1:8384`).

---

## Pattern Syntax & Rule Modifiers

Syncthing evaluates `.stignore` top to bottom; the **first matching rule wins**. Blank lines are skipped, and lines starting with `//` act as comments.

| Pattern / Prefix | Scope & Matching Behavior | Example |
| :--- | :--- | :--- |
| `name` | Matches file or directory `name` at **any** directory depth inside the shared folder. | `node_modules` |
| `/name` | Anchors the match strictly to the **root** of the shared folder. | `/build` |
| `*` | Matches zero or more characters within a single path segment (does not cross `/`). | `*.log` |
| `**` | Matches zero or more directory levels recursively. | `packages/**/dist` |
| `!pattern` | **Negates** a later broader ignore rule (place `!` exceptions **above** the broad rule because the first match wins). | `!important.log` |
| `(?i)` | Enables **case-insensitive** matching for the pattern. Combine prefixes separately as `(?d)(?i)`, never `(?di)`. | `(?i)thumbs.db` |
| `(?d)` | Marks matched files as **deletable**: allows Syncthing to delete ignored junk files if they block removal of an otherwise deleted parent directory. | `(?d).DS_Store` |
| `#include <file>` | Loads patterns from another file relative to the folder root (that file *is* synchronized unless also ignored). | `#include .stignore-shared` |

---

## Procedure

### Option A: Configure Patterns in the Web GUI

1. Open the Syncthing Web GUI (`http://127.0.0.1:8384`) and expand your target folder under **Folders**.
2. Select **Edit**, then switch to the **Ignore Patterns** tab.
3. Enter your rules one per line, placing `!` negation exceptions **before** broader wildcard rules:

    ```text
    // Keep production environment template even though .env* is ignored below
    !/.env.example
    .env
    .env.*

    // Language dependency & build caches
    node_modules
    .venv
    __pycache__
    *.py[cod]
    /dist
    /target

    // Deletable OS metadata & editor swap files
    (?d).DS_Store
    (?d)(?i)thumbs.db
    (?d)(?i)desktop.ini
    (?d)*~
    (?d).*.swp
    ```

4. Select **Save**. Syncthing writes `.stignore` to the root of the folder on disk and triggers an immediate rescan.

### Option B: Share Common Ignore Rules Across All Peers (`#include`)

Because `.stignore` stays local to one device, team workspaces often store shared exclusions in a tracked file inside the folder:

1. Create a file named `.stglobalignore` in the root of your shared folder containing your common rules (such as `node_modules`, `.venv`, and `(?d).DS_Store`).
2. Wait for `.stglobalignore` to synchronize to every peer device.
3. On each device, open **Edit** > **Ignore Patterns** (or edit `.stignore` directly) and add a single directive:

    ```text
    #include .stglobalignore
    ```

4. Select **Save** on each device.

!!! warning "Missing `#include` Targets Halt Scanning"
    If a file referenced by `#include` does not exist on disk or is included recursively, Syncthing stops scanning the folder and raises a folder error until the file exists. Ensure `.stglobalignore` finishes syncing before adding `#include .stglobalignore` on remote peers.

---

## Verification

1. Expand the folder card in the Web GUI after saving your patterns.
2. Confirm **Folder Status** returns to `Up to Date` with zero `#include` syntax errors.
3. Inspect **Local State** versus **Reduced by Ignore Patterns** (displayed when local ignored items exist): create a test file matching an ignored rule (for example, `test.log` when `*.log` is ignored), click **Rescan**, and confirm remote peers do **not** receive `test.log`.

## Rollback / Next Steps

- **Rollback:** Open **Edit** > **Ignore Patterns**, remove the unwanted rule lines, select **Save**, and click **Rescan** to index previously excluded files.
- **Related Reference:** See [Configuration & Paths Reference](../reference/configuration.md) for folder marker and rescan interval defaults, or [Troubleshooting Matrix](../reference/troubleshooting.md) if ignored files prevent directory deletion.
