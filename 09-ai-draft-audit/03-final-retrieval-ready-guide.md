# Syncthing Ignore Patterns (`.stignore`) and File Versioning: Verified Reference and Configuration Guide

This guide documents verified procedures, syntax rules, `config.xml` parameters, and behavioral constraints for configuring Syncthing ignore patterns (`.stignore`) and Syncthing File Versioning. Every section is written as a self-contained topic for direct human scanning and accurate retrieval by AI search and RAG pipelines.

---

## Syncthing Ignore Patterns (`.stignore`): Scope and Evaluation Order

Syncthing ignore patterns exclude local files and directories from scanning, indexing, and synchronization inside a single shared folder. Every shared folder reads its ignore rules from a plain-text file named `.stignore` stored in the root directory of that folder.

- **Local-Only Scope:** Syncthing **never** synchronizes `.stignore` across peer devices. Each peer evaluates its own local `.stignore` file independently.
- **First-Match-Wins Evaluation:** Syncthing evaluates `.stignore` rules sequentially from top to bottom and stops at the **first** pattern that matches a file path. Place `!` negation (include) exceptions **above** broader ignore patterns.
- **Sharing Rules Across Devices:** To apply consistent exclusions across multiple peers, place shared patterns in a separate tracked file (such as `.stglobalignore`) inside the synced folder, wait for that file to synchronize, and add `#include .stglobalignore` to each device's local `.stignore`.

---

## Syncthing `.stignore` Pattern Syntax, Wildcards, and Prefixes

Syncthing `.stignore` files use line-delimited glob patterns with Syncthing-specific comment and modifier rules that differ from `.gitignore`.

| Syntax / Prefix | Verified Behavior in Syncthing `.stignore` | Valid Example | Invalid Trap to Avoid |
| :--- | :--- | :--- | :--- |
| `//` *(column 1)* | Marks a full-line comment ignored by the pattern matcher. | `// Dependency caches` | Do **not** use `#` for comments (matches literal `#` filenames) or trailing `//` comments after a pattern. |
| `name` | Matches file or directory `name` at any depth inside the shared folder. | `node_modules` | — |
| `/name` | Anchors matching strictly to the root directory of the shared folder. | `/dist` | — |
| `*` | Matches zero or more characters within a single path segment (does not cross `/`). | `*.log` | — |
| `**` | Matches zero or more nested directory levels recursively. | `packages/**/build` | — |
| `!pattern` | Negates exclusion (forces matching files to sync). Must appear **above** broader exclusion rules because the first match wins. | `!/.env.example` above `.env.*` | Placing `!/.env.example` **below** `.env*` leaves `.env.example` permanently ignored. |
| `(?i)` | Enables case-insensitive pattern matching on the current line. | `(?i)thumbs.db` | — |
| `(?d)` | Marks matched files as deletable so Syncthing can remove ignored junk files when deleting an otherwise empty directory. | `(?d).DS_Store` | — |
| `(?d)(?i)` | Applies both deletable and case-insensitive modifiers (in either order). | `(?d)(?i)thumbs.db` | Never bundle flags inside one parenthetical: `(?di)` is **invalid** in Syncthing. |
| `#include <file>` | Loads ignore patterns from `<file>` relative to the shared folder root. Missing or circular `#include` targets halt folder scanning with an error. | `#include .stglobalignore` | Adding `#include` before the target file exists on disk halts scanning. |

### Verified Production `.stignore` Example

```text
// Keep environment template synchronized (placed ABOVE broader .env exclusions)
!/.env.example
.env
.env.*

// Exclude local dependency caches and logs
node_modules
.venv
__pycache__
*.log

// Exclude OS metadata case-insensitively and permit deletion during folder cleanup
(?d)(?i).DS_Store
(?d)(?i)thumbs.db
(?d)(?i)desktop.ini
```

---

## How to Configure `.stignore` Locally and Share Rules with `#include`

Configure `.stignore` through the Syncthing Web GUI or by editing the `.stignore` file directly in the folder root on disk.

### Configure `.stignore` on One Device

1. Open the Syncthing Web GUI (default `http://127.0.0.1:8384`).
2. Expand the target folder under **Folders** and select **Edit**.
3. Select the **Ignore Patterns** tab.
4. Paste your verified `.stignore` patterns with `!` negation rules placed above broad wildcard exclusions and full-line `//` comments only.
5. Select **Save**. Syncthing writes `.stignore` to the folder root and rescans the directory automatically.

### Share Common Ignore Patterns Across Multiple Peers via `#include`

1. Create a file named `.stglobalignore` in the root of your shared folder on **Device A** containing your shared ignore rules.
2. Wait for `.stglobalignore` to synchronize to all peer devices and confirm folder status reads `Up to Date`.
3. On each peer device, open **Folders** > *(expand folder)* > **Edit** > **Ignore Patterns**, add `#include .stglobalignore`, and select **Save**.

---

## Syncthing File Versioning: Scope, Trigger Rules, and Storage Location

Syncthing File Versioning archives older revisions of synchronized files when incoming updates from a **remote device** replace or delete those files.

- **Remote-Change Trigger Only:** Syncthing File Versioning does **not** archive files when you edit or delete them directly on the local machine. If you delete a file on **Device A**, **Device A** does not archive a copy locally; instead, **Device B** archives its prior copy before applying **Device A**'s deletion (provided File Versioning is enabled on **Device B**). Enable File Versioning on remote peers or a dedicated backup node to protect against accidental local deletion.
- **Default Archive Directory (`.stversions/`):** Built-in strategies archive displaced files inside a hidden `.stversions/` folder at the root of the shared folder. Syncthing excludes `.stversions/` from synchronization automatically.
- **Custom Versions Path Constraint:** If you configure a custom **Versions Path** outside the shared folder, place it on the **same filesystem/partition** as the shared folder so atomic file moves succeed without cross-device move errors.
- **Timestamp Naming Convention:** Simple File Versioning and Staggered File Versioning insert `~YYYYMMDD-HHMMSS` immediately before the file extension (for example, `report~20261212-093015.md`).

---

## Syncthing File Versioning Strategies and Parameter Reference

Syncthing provides four built-in File Versioning strategies under **Folders** > *(expand folder)* > **Edit** > **File Versioning**.

| Strategy (`config.xml` `type`) | Archive Behavior | Web GUI Parameter (Units) | `config.xml` Parameter (Units) | Default Value |
| :--- | :--- | :--- | :--- | :--- |
| **Trash Can File Versioning** (`trashcan`) | Moves replaced/deleted files to `.stversions/` at their original relative path (retains only the latest displaced copy per path). | **Clean out after** (`days`) | `cleanoutDays` (`days`) | `0` (keep forever) |
| **Simple File Versioning** (`simple`) | Moves replaced/deleted files to `.stversions/` with `~YYYYMMDD-HHMMSS` timestamps up to a fixed count per file. | **Keep Versions** (`count`), **Clean out after** (`days`) | `keep` (`count`), `cleanoutDays` (`days`) | `keep="5"`, `cleanoutDays="0"` |
| **Staggered File Versioning** (`staggered`) | Retains decaying time-interval snapshots in `.stversions/` with `~YYYYMMDD-HHMMSS` timestamps. | **Maximum Age** (`days`), **Versions Path** (`path`) | `maxAge` (**seconds**), `cleanInterval` (`seconds`), `versionsPath` (`path`) | `maxAge="31536000"` (`365` days; `0` = forever) |
| **External File Versioning** (`external`) | Invokes a custom executable or script before applying a remote replacement or deletion. | **Command** (`command string`) | `command` (`string`) | None (required when selected) |

### Staggered File Versioning Retention Schedule and XML Unit Warning

Syncthing Staggered File Versioning preserves snapshots at progressively wider intervals as versions age:

1. **First hour:** Keeps at most one version per `30` seconds.
2. **First day:** Keeps at most one version per `1` hour.
3. **First 30 days:** Keeps at most one version per `1` day.
4. **Beyond 30 days up to `maxAge`:** Keeps at most one version per `1` week (`0` disables expiration).

> **Critical XML Unit Difference:** The Syncthing Web GUI **Maximum Age** field accepts **days** (`365`), whereas `config.xml` stores `maxAge` in **seconds** (`31536000` for 365 days). Writing `val="365"` directly into `config.xml` purges archived versions after **6 minutes and 5 seconds**.

Verified `config.xml` excerpt for 365-day Staggered File Versioning:

```xml
<versioning type="staggered">
    <param key="cleanInterval" val="3600"/>
    <param key="maxAge" val="31536000"/>
</versioning>
```

### External File Versioning Placeholders and Script Contract

Syncthing External File Versioning executes your configured command immediately before replacing or deleting a file via remote sync.

- **Supported Path Placeholders:** Pass `%FOLDER_PATH%` (absolute path to the shared folder root) and `%FILE_PATH%` (path to the file relative to `%FOLDER_PATH%`).
- **Mandatory File-Removal Contract:** Your external script **must move or delete** `%FOLDER_PATH%/%FILE_PATH%` itself and exit with code `0`. If the original file remains on disk after the script exits, Syncthing aborts the sync update with an error.

Verified External File Versioning command example:

```text
/usr/local/bin/archive-syncthing-version.sh %FOLDER_PATH% %FILE_PATH%
```

---

## How to Configure and Restore Syncthing File Versioning

### Enable File Versioning via the Web GUI

1. Open the Syncthing Web GUI (`http://127.0.0.1:8384`), expand your target folder under **Folders**, and select **Edit**.
2. Select the **File Versioning** tab.
3. Choose a strategy from the **File Versioning** dropdown (**Trash Can File Versioning**, **Simple File Versioning**, **Staggered File Versioning**, or **External File Versioning**).
4. Enter retention parameters (for example, **Maximum Age**: `365` days for Staggered, or **Keep Versions**: `5` for Simple).
5. Select **Save**.

### Restore an Archived Version from `.stversions/`

1. Expand the shared folder in the Syncthing Web GUI and select **Versions** (available when `.stversions/` contains archived revisions).
2. Locate the target file and timestamp, select **Restore**, and confirm to move the archived revision back to its active location.

---

## Syncthing Configuration Paths and Verification Commands

Syncthing runs per user by default and stores `config.xml`, TLS identity keys (`cert.pem`, `key.pem`), and the index database in OS-specific user directories. Shut down Syncthing before editing `config.xml` manually, or use `syncthing cli` against a running instance.

| Operating System | Default Configuration & State Directory (`v1.27+` / `v2.x`) | Legacy / Fallback Path |
| :--- | :--- | :--- |
| **Linux / Unix** | `$XDG_STATE_HOME/syncthing` (`~/.local/state/syncthing`) | `$XDG_CONFIG_HOME/syncthing` (`~/.config/syncthing`) if pre-existing |
| **macOS** | `~/Library/Application Support/Syncthing` | Same directory |
| **Windows** | `%LOCALAPPDATA%\Syncthing` | Same directory |

### Verified Syncthing Diagnostic Commands

- **Print active resolved paths (`config.xml`, keys, database, logs):**

    ```bash
    syncthing paths
    ```

- **Inspect live folder configuration through the REST CLI:**

    ```bash
    syncthing cli config folders <folder-id> dump-json
    ```

---

## Retrieval-Ready FAQ: Common `.stignore` and File Versioning Questions

### Does Syncthing synchronize `.stignore` between devices?
No. Syncthing never synchronizes `.stignore` across devices. To share ignore patterns cluster-wide, store them in a tracked file (such as `.stglobalignore`) inside the folder and reference `#include .stglobalignore` inside each peer's local `.stignore`.

### Why is my `!` negation rule in `.stignore` still being ignored?
Syncthing evaluates `.stignore` top to bottom and stops at the first matching rule. Move the `!` negation pattern **above** any broader wildcard or directory pattern that matches the same path.

### Why did Syncthing File Versioning not archive a file I deleted locally?
Syncthing File Versioning only archives files overwritten or deleted by changes received from a **remote device**. Check `.stversions/` on your other connected peer devices where File Versioning is enabled.

### Why are Staggered File Versioning archives disappearing after a few minutes when configured in `config.xml`?
In `config.xml`, the Staggered `maxAge` parameter is measured in **seconds**, not days. Setting `val="365"` purges archives after 6 minutes and 5 seconds; use `val="31536000"` for 365 days (or configure days in the Web GUI **Maximum Age** field).
