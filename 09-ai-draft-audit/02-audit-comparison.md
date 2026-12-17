# Technical Fact-Check & Editorial Audit Log: AI Draft vs. Verified Revision

This audit log records every factual error, hallucinated CLI command, syntax defect, UI mismatch, and RAG-retrieval flaw identified by checking [`01-raw-ai-draft.md`](./01-raw-ai-draft.md) line by line against official Syncthing documentation (`docs.syncthing.net`).

---

## 1. Audit Summary & Defect Breakdown

| Metric / Severity | Count | Risk Summary |
| :--- | :---: | :--- |
| **Total Logged Defects** | **12** | Complete technical and structural audit across 64 lines of baseline prose and code |
| **Critical** (Data Loss / Nonexistent Command / Broken Sync Scope) | **3** | `AUD-01` (`.stignore` sync claim), `AUD-05` (hallucinated CLI commands), `AUD-06` (local-edit versioning claim) |
| **High** (Silent Rule Failure / Premature Purge / Script Failure) | **5** | `AUD-02` (`#` & inline `//` comments), `AUD-03` (`(?di)` prefix), `AUD-04` (inverted `!` precedence), `AUD-09` (`maxAge` seconds vs. days), `AUD-10` (external script placeholders & deletion contract) |
| **Medium** (Wrong UI Labels / Paths / RAG Chunking Defects) | **4** | `AUD-07` (Web GUI paths), `AUD-08` (`.stversions/` & timestamps), `AUD-11` (OS config paths), `AUD-12` (generic headings, dangling pronouns, promotional filler) |

---

## 2. Side-by-Side Audit Ledger: AI Draft vs. Verified Revision

| ID | Severity & Category | Draft Ref | Unedited AI Draft Claim (`01-raw-ai-draft.md`) | Verified Syncthing Reality & Operational Impact | Verified Revision |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`AUD-01`** | **Critical**<br>Behavioral Hallucination | L13 | *"Syncthing automatically synchronizes `.stignore` to every connected peer so the entire cluster shares the exact same exclusions."* | **False.** `.stignore` is strictly local to the host device and is **never** synchronized across peers (`docs.syncthing.net/users/ignoring.html`). Teams relying on this claim leak `node_modules/` and `.env` files from unconfigured peers. | State explicitly that `.stignore` stays local. To share common exclusions, commit rules in a synced file (e.g., `.stglobalignore`) and reference it locally with `#include .stglobalignore`. |
| **`AUD-02`** | **High**<br>Syntax Error (Comments) | L15, L18–L26 | Uses `# Ignore dependency caches` and inline `*.log // temporary application logs` inside `.stignore`. | **Invalid syntax.** `.stignore` comments must start at column 1 with `//`. Lines starting with `#` (other than `#include`) match literal filenames beginning with `#`; mid-line `//` matches literal slashes (`users/ignoring.html`), breaking `*.log` matching completely. | Replace `#` comments with full-line `//` comments and remove all trailing inline comments from pattern lines. |
| **`AUD-03`** | **High**<br>Syntax Error (Modifier Prefix) | L15, L27–L28 | Combines modifier flags into `(?di).DS_Store` and `(?di)thumbs.db`. | **Invalid syntax.** Official Syncthing docs explicitly forbid combining modifiers inside one pair of parentheses (`(?di)` does not parse as both flags). Ignored OS metadata then blocks remote directory deletions. | Write each modifier in its own parentheses in any order: `(?d)(?i).DS_Store` and `(?d)(?i)thumbs.db`. |
| **`AUD-04`** | **High**<br>Logic Error (Evaluation Order) | L15, L22–L24 | Places broad rule `*.env` **above** negation exception `!.env.example`. | **Inverted precedence.** Unlike `.gitignore` (last-match-wins), Syncthing evaluates `.stignore` top to bottom with **first-match-wins**. Because `*.env` matches first (or `.env*` matches first), `!.env.example` below it is unreachable. | Place `!` negation exceptions **above** the broader exclusion pattern (`!/.env.example` followed by `.env` and `.env.*`). |
| **`AUD-05`** | **Critical**<br>Hallucinated CLI Commands | L33, L43 | Instructs running `syncthing --validate-ignore ~/Sync/.stignore` and `syncthing versioning --enable staggered --folder default`. | **Nonexistent binary flags/subcommands.** Neither `--validate-ignore` nor a `versioning` subcommand exists in `syncthing(1)`. Both commands immediately fail with CLI parse errors. | Document real commands: inspect active paths with `syncthing paths`, query/mutate live config via `syncthing cli config folders <id> ...`, or inspect **Edit** > **Ignore Patterns** / **File Versioning** in the Web GUI. |
| **`AUD-06`** | **Critical**<br>Behavioral Hallucination (Data Loss) | L46 | *"When enabled, this feature automatically backs up every local save and local deletion on the machine where you edit files."* | **False (data-loss hazard).** File Versioning archives a displaced copy **only** when an overwrite or deletion arrives from a **remote peer** (`users/versioning.html`). Deleting a file locally while offline is **not** archived on that machine. | State clearly that File Versioning triggers only on incoming remote changes, and advise enabling versioning on remote peers or a dedicated backup node to protect against local accidental deletion. |
| **`AUD-07`** | **Medium**<br>Wrong UI Labels | L13, L40 | References **Settings** > **Sync Rules** > **Exclusions** and **Folder Options** > **Backup History** > **Retention Mode**. | **Fabricated UI labels.** None of these menu paths exist in the Syncthing Web GUI. | Use exact Web GUI paths: **Folders** > *(expand folder)* > **Edit** > **Ignore Patterns** tab, and **Edit** > **File Versioning** tab (**Trash Can**, **Simple**, **Staggered**, **External**). |
| **`AUD-08`** | **Medium**<br>Wrong Path & Naming Format | L46 | Claims versions save into `.syncthing-versions/` named `report.md.v1` and `report.md.bak`. | **Incorrect directory and filename format.** Default archive folder is `.stversions/` (auto-excluded from sync). Simple and Staggered strategies append `~YYYYMMDD-HHMMSS` before the file extension (`report~20261212-093015.md`). | Document `.stversions/` (with optional **Versions Path** override on the same filesystem) and exact `~YYYYMMDD-HHMMSS` timestamp formatting. |
| **`AUD-09`** | **High**<br>Wrong XML Unit (`maxAge`) | L48–L53 | Shows `<param key="maxAge" val="365"/>` in `config.xml` to retain Staggered versions for 365 days. | **Unit mismatch (severe silent purge).** While the Web GUI **Maximum Age** field accepts **days**, `config.xml` stores `maxAge` in **seconds** (`31536000` = 365 days). Setting `val="365"` purges version history after **6 minutes and 5 seconds**. | Correct XML to `<param key="maxAge" val="31536000"/>` and explicitly contrast GUI units (days) against `config.xml` units (seconds) in a parameter table. |
| **`AUD-10`** | **High**<br>Wrong External Contract | L55–L61 | Uses `{folder}` / `{file}` placeholders and claims *"Syncthing deletes the original file automatically after your script copies it."* | **Broken script contract.** Official tokens are `%FOLDER_PATH%` (absolute folder root) and `%FILE_PATH%` (relative file path). Furthermore, the external script **must move or delete** the original file itself (`users/versioning.html`); leaving it on disk causes sync errors. | Replace placeholders with `%FOLDER_PATH%` and `%FILE_PATH%`, and explicitly document the requirement that the script remove or move `%FOLDER_PATH%/%FILE_PATH%` and exit with code `0`. |
| **`AUD-11`** | **Medium**<br>Wrong Default Config Paths | L36 | Claims Linux uses `/etc/syncthing/config.xml` and Windows uses `C:\ProgramData\Syncthing\config.xml`. | **Incorrect defaults.** Syncthing runs per-user by default: `$XDG_STATE_HOME/syncthing` (`~/.local/state/syncthing`, fallback `~/.config/syncthing`) on Linux, `~/Library/Application Support/Syncthing` on macOS, and `%LOCALAPPDATA%\Syncthing` on Windows. | Provide an OS default-path table and direct operators to run `syncthing paths` to verify active directories on any host. |
| **`AUD-12`** | **Medium**<br>Structural & RAG-Retrieval Flaws | L7–L61 | Generic headings (`Overview`, `Configuration`, `More Options`), mixed topics in dense paragraphs, dangling pronouns (*"this feature"*, *"it"*), and marketing adjectives (*"effortless"*, *"bulletproof"*, *"seamless"*). | **Poor scanability and broken RAG chunking.** Vector chunkers splitting on `##` headings produce ambiguous chunks lacking the entity name (`Syncthing`, `.stignore`, `Staggered File Versioning`) and dilute retrieval precision. | Restructure [`03-final-retrieval-ready-guide.md`](./03-final-retrieval-ready-guide.md) into self-contained, entity-explicit H2 topics with front-loaded answers, parameter tables, explicit constraints, and factual prose. |

---

## 3. Side-by-Side Code Comparisons

### Comparison 1: `.stignore` Pattern Block (`AUD-02`, `AUD-03`, `AUD-04`)

| Unedited AI Draft (4 Defects) | Verified Revision (0 Defects) |
| :--- | :--- |
| ```text`<br>`# Ignore dependency caches and logs`<br>`node_modules/`<br>`*.log // temporary application logs`<br>``<br>`# Ignore all environment files except template`<br>`*.env`<br>`!.env.example`<br>``<br>`# Ignore OS metadata and allow deletion`<br>`(?di).DS_Store`<br>`(?di)thumbs.db`<br>``` | ```text`<br>`// Keep template synced (placed ABOVE broader .env rules)`<br>`!/.env.example`<br>`.env`<br>`.env.*`<br>``<br>`// Dependency caches and temporary application logs`<br>`node_modules`<br>`*.log`<br>``<br>`// Deletable, case-insensitive OS metadata`<br>`(?d)(?i).DS_Store`<br>`(?d)(?i)thumbs.db`<br>``` |

### Comparison 2: Staggered File Versioning in `config.xml` (`AUD-09`)

- **AI Draft (purges history after 6 minutes 5 seconds!):**
  ```xml
  <versioning type="staggered">
      <param key="maxAge" val="365"/>
  </versioning>
  ```
- **Verified Revision (retains history for 365 days = `31,536,000` seconds):**
  ```xml
  <versioning type="staggered">
      <param key="cleanInterval" val="3600"/>
      <param key="maxAge" val="31536000"/>
  </versioning>
  ```

### Comparison 3: External File Versioning Command (`AUD-10`)

- **AI Draft (invalid tokens + fails to remove source file):**
  ```text
  /usr/local/bin/backup-hook.sh {folder} {file}
  ```
- **Verified Revision (official tokens; script moves/removes `%FOLDER_PATH%/%FILE_PATH%` before exiting `0`):**
  ```text
  /usr/local/bin/archive-syncthing-version.sh %FOLDER_PATH% %FILE_PATH%
  ```
