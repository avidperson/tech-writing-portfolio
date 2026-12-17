# `doccheck` — Documentation Link, Heading & Table CLI Utility (`08-doc-automation-utility/`)

## Case Study

### Project Goal & Audience
Provide technical writers, documentation engineers, and CI maintainers with a zero-runtime-dependency Python CLI (`doccheck`) that detects broken links, missing anchors, and heading skips across Markdown and DITA XML repositories while converting CSV data into Markdown or OASIS DITA CALS tables.

### Scope & Ownership
Designed and implemented the `doccheck` Python package (`pyproject.toml`, `src/doccheck/`), sample Markdown, DITA 1.3 XML, and CSV fixtures (`samples/`), a nineteen-test `pytest` suite (`tests/`), and this CLI reference guide verified against live executions on `../01-docs-as-code-portal/`.

### Tools & Workflow
Built exclusively on Python 3.10+ standard library modules (`argparse`, `csv`, `urllib`, `xml.parsers.expat`, `concurrent.futures`), executed nineteen `pytest` unit and integration tests inside an isolated `.venv` (including an ephemeral local HTTP server testing `HEAD`-to-`GET` fallback), and verified every flag against `--help`.

### Key Editorial Decisions
Scoped fenced and inline code spans out of Markdown scanning to prevent false link alerts, surfaced exact `file:line: [RULE_ID]` diagnostics with deterministic CI exit codes (`0`, `1`, `2`), and organized reference tables separately for `scan` options, `csv2table` options, rule IDs, and runtime errors.

### Deliverable Links
- Package & CLI Source: [`pyproject.toml`](./pyproject.toml), [`src/doccheck/cli.py`](./src/doccheck/cli.py), [`src/doccheck/scanner.py`](./src/doccheck/scanner.py), [`src/doccheck/csv_converter.py`](./src/doccheck/csv_converter.py)
- Samples & Tests: [`samples/`](./samples/tables/cli-exit-codes.csv), [`tests/`](./tests/test_scanner.py)

---

## 1. Installation & Quick Verification

`doccheck` requires **Python 3.10+** and uses zero third-party runtime packages (`pytest` is optional for running the test suite).

=== "Linux / macOS"

```bash
cd 08-doc-automation-utility
python3 -m venv .venv
./.venv/bin/pip install -e ".[dev]"
./.venv/bin/doccheck --version
./.venv/bin/pytest
```

=== "Windows (PowerShell)"

```powershell
cd 08-doc-automation-utility
python -m venv .venv
.\.venv\Scripts\pip install -e ".[dev]"
.\.venv\Scripts\doccheck --version
.\.venv\Scripts\pytest
```

Expected version output:

```text
doccheck 0.1.0
```

---

## 2. CLI Subcommands & Flag Reference

```text
doccheck [--version] [-h] {scan,csv2table} ...
```

### `doccheck scan <path>` Options

Recursively scans Markdown (`.md`, `.markdown`) and XML/DITA (`.xml`, `.dita`, `.ditamap`) files for broken internal/external links, missing heading slugs or XML `@id` anchors, malformed XML, and heading hierarchy violations.

| Argument / Flag | Value / Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `path` | `PATH` *(required)* | — | Target directory or single file path to scan. |
| `--check-external` | `flag` | `False` | Probe `http://` and `https://` URLs concurrently via `HEAD` with automatic `GET` fallback on HTTP `400`/`403`/`404`/`405`/`501`. |
| `--timeout SECONDS` | `float` | `10.0` | Per-request network timeout in seconds when `--check-external` is enabled (`> 0`). |
| `--max-workers N` | `int` | `4` | Concurrent worker threads used for deduplicated external URL probes (`>= 1`). |
| `--allow-multiple-h1` | `flag` | `False` | Suppress `MULTIPLE_H1` when a single Markdown file intentionally contains multiple `#` headings. |
| `--exclude GLOB` | `string` *(repeatable)* | `[]` | Exclude relative file paths or basenames matching `GLOB` (for example, `--exclude "style-guide.md"`). |
| `--no-default-excludes` | `flag` | `False` | Disable built-in directory exclusions (`.git`, `.venv`, `venv`, `node_modules`, `__pycache__`, `site`, `dist`, `build`, `.cache`). |
| `--format {text,json}` | `enum` | `text` | Render human-readable `text` lines or structured `json` report output for CI artifacts. |
| `-o FILE`, `--output FILE` | `PATH` | `stdout` | Write the rendered scan report to `FILE` instead of standard output. |

### `doccheck csv2table <csv_file>` Options

Transforms a delimited CSV file (or `-` from `stdin`) into a padded GitHub-Flavored Markdown table or a well-formed OASIS DITA 1.3 CALS XML `<table>`.

| Argument / Flag | Value / Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `csv_file` | `PATH \| -` *(required)* | — | Path to input `.csv` file, or `-` to read CSV content from standard input. |
| `-t`, `--to {markdown,dita}` | `enum` | `markdown` | Target table format: GitHub-Flavored `markdown` or OASIS DITA 1.3 CALS XML (`dita`). |
| `-o FILE`, `--output FILE` | `PATH` | `stdout` | Write generated table markup to `FILE` instead of standard output. |
| `--delimiter CHAR` | `char` | `,` | Single-character CSV field delimiter (for example, `;` or `\t`). |
| `--align LIST` | `string` | All `left` | Comma-separated column alignments (`left`, `center`, `right`) matching exact CSV column count. |
| `--title TEXT` | `string` | Omitted | Adds `<title>TEXT</title>` inside DITA `<table>` or a bold `**TEXT**` caption above Markdown output. |
| `--table-id ID` | `string` | `tbl_<stem>` | Sets the sanitized XML `id` attribute on DITA `<table>` elements (defaults to `tbl_<filename>`). |

### Process Exit Codes

| Exit Code | Meaning | CI Pipeline Interpretation |
| :-: | :--- | :--- |
| `0` | Success (`0` scan findings, or CSV table converted cleanly) | Pass job step |
| `1` | Validation failure (`1` or more link, anchor, XML, or heading findings) | Fail PR quality gate and display `file:line` report |
| `2` | CLI usage error, missing input path, malformed CSV row count, or unwritable `-o` path | Fix pipeline command invocation or input file |

---

## 3. Verified Input & Output Examples

Every command and output block below was executed locally using `doccheck 0.1.0`.

### Example A: Clean Mixed Markdown + DITA XML Directory (`Exit Code 0`)

```bash
doccheck scan samples/clean-docs
```

```text
doccheck scan target: samples\clean-docs
Scanned 3 file(s) (2 Markdown, 1 XML/DITA) | Headings: 8 | Internal links: 8 | External links: 0
Result: PASS (0 issues found)
```

### Example B: Defective Markdown + DITA XML Sample Audit (`Exit Code 1`)

```bash
doccheck scan samples/defective-docs
```

```text
doccheck scan target: samples\defective-docs
Scanned 2 file(s) (1 Markdown, 1 XML/DITA) | Headings: 5 | Internal links: 4 | External links: 0
Result: FAIL (7 issue(s) found)

  broken-guide.md:5: [HEADING_SKIP] Heading level jumped from H1 to H3 ('Skipped H2 Directly to H3'); expected H2 or shallower.
  broken-guide.md:9: [MULTIPLE_H1] Multiple H1 headings in one document ('Duplicate Top-Level H1').
  broken-guide.md:11: [BROKEN_ANCHOR] Anchor '#section-does-not-exist' not found in 'broken-guide.md'.
  broken-guide.md:11: [BROKEN_INTERNAL_LINK] Target path does not exist: './deleted-architecture.md'.
  broken-topic.dita:6: [EMPTY_XML_TITLE] <title> element is empty.
  broken-topic.dita:7: [BROKEN_ANCHOR] XML/DITA ID '#ha_cluster/nonexistent_id' not found in 'broken-topic.dita'.
  broken-topic.dita:7: [BROKEN_INTERNAL_LINK] Target path does not exist: 'missing-runbook.dita'.
```

### Example C: Real Cross-Project Audit Against `../01-docs-as-code-portal/`

1. Scanning the nine authored Syncthing portal topics (`../01-docs-as-code-portal/docs`):

    ```bash
    doccheck scan ../01-docs-as-code-portal/docs
    ```

    ```text
    doccheck scan target: ..\01-docs-as-code-portal\docs
    Scanned 9 file(s) (9 Markdown, 0 XML/DITA) | Headings: 67 | Internal links: 26 | External links: 0
    Result: PASS (0 issues found)
    ```

2. Scanning the entire `../01-docs-as-code-portal` root directory uncovers a real CommonMark nested-fence edge case in `style-guide.md` (where a 3-backtick ` ```markdown ` template encloses an inner 3-backtick ` ```bash ` block, exposing placeholder link `../reference/<target>.md` on line 56), and excluding that template file restores a clean CI pass:

    ```bash
    doccheck scan ../01-docs-as-code-portal
    ```

    ```text
    doccheck scan target: ..\01-docs-as-code-portal
    Scanned 13 file(s) (13 Markdown, 0 XML/DITA) | Headings: 96 | Internal links: 45 | External links: 0
    Result: FAIL (1 issue(s) found)

      style-guide.md:56: [BROKEN_INTERNAL_LINK] Target path does not exist: '../reference/<target>.md'.
    ```

    ```bash
    doccheck scan ../01-docs-as-code-portal --exclude style-guide.md
    ```

    ```text
    doccheck scan target: ..\01-docs-as-code-portal
    Scanned 12 file(s) (12 Markdown, 0 XML/DITA) | Headings: 88 | Internal links: 44 | External links: 0
    Result: PASS (0 issues found)
    ```

### Example D: CSV Conversion to Markdown & OASIS DITA 1.3 CALS XML

Input file ([`samples/tables/cli-exit-codes.csv`](./samples/tables/cli-exit-codes.csv)):

```csv
Exit Code,Rule / Condition,Retry Policy,Operator Action
0,Scan passed (0 findings),None,Proceed with static site publish
1,Link | anchor | heading defect detected,Do not retry,Inspect file:line diagnostics & fix source markup
2,Invalid CLI flag or unreadable input (<path>),Do not retry,Verify file path & command syntax via doccheck --help
```

1. **Convert to aligned Markdown (`|` pipes escaped automatically):**

    ```bash
    doccheck csv2table samples/tables/cli-exit-codes.csv --to markdown --align center,left,center,left
    ```

    ```markdown
    | Exit Code | Rule / Condition                              | Retry Policy | Operator Action                                       |
    | :-------: | :-------------------------------------------- | :----------: | :---------------------------------------------------- |
    |     0     | Scan passed (0 findings)                      |     None     | Proceed with static site publish                      |
    |     1     | Link \| anchor \| heading defect detected     | Do not retry | Inspect file:line diagnostics & fix source markup     |
    |     2     | Invalid CLI flag or unreadable input (<path>) | Do not retry | Verify file path & command syntax via doccheck --help |
    ```

2. **Convert to OASIS DITA 1.3 CALS XML (`&` and `<path>` escaped automatically):**

    ```bash
    doccheck csv2table samples/tables/cli-exit-codes.csv --to dita --align center,left,center,left --title "doccheck CLI Exit Codes" --table-id tbl_cli_exit_codes
    ```

    ```xml
    <table id="tbl_cli_exit_codes" frame="all" rowsep="1" colsep="1">
      <title>doccheck CLI Exit Codes</title>
      <tgroup cols="4">
        <colspec colnum="1" colname="col1" align="center"/>
        <colspec colnum="2" colname="col2" align="left"/>
        <colspec colnum="3" colname="col3" align="center"/>
        <colspec colnum="4" colname="col4" align="left"/>
        <thead>
          <row>
            <entry colname="col1">Exit Code</entry>
            <entry colname="col2">Rule / Condition</entry>
            <entry colname="col3">Retry Policy</entry>
            <entry colname="col4">Operator Action</entry>
          </row>
        </thead>
        <tbody>
          <row>
            <entry colname="col1">0</entry>
            <entry colname="col2">Scan passed (0 findings)</entry>
            <entry colname="col3">None</entry>
            <entry colname="col4">Proceed with static site publish</entry>
          </row>
          <row>
            <entry colname="col1">1</entry>
            <entry colname="col2">Link | anchor | heading defect detected</entry>
            <entry colname="col3">Do not retry</entry>
            <entry colname="col4">Inspect file:line diagnostics &amp; fix source markup</entry>
          </row>
          <row>
            <entry colname="col1">2</entry>
            <entry colname="col2">Invalid CLI flag or unreadable input (&lt;path&gt;)</entry>
            <entry colname="col3">Do not retry</entry>
            <entry colname="col4">Verify file path &amp; command syntax via doccheck --help</entry>
          </row>
        </tbody>
      </tgroup>
    </table>
    ```

---

## 4. Diagnostic Rules & Common Error Messages

### Scanner Diagnostic Rules (`Exit Code 1`)

| Rule ID | Applies To | Trigger Condition | Corrective Action |
| :--- | :--- | :--- | :--- |
| `BROKEN_INTERNAL_LINK` | Markdown, XML/DITA | Relative link, image `src`, `<xref href>`, `<topicref href>`, or `conref` file does not exist on disk. | Fix the relative path, restore the target file, or exclude intentional template files with `--exclude`. |
| `BROKEN_ANCHOR` | Markdown, XML/DITA | Target file exists, but `#heading-slug` (Markdown) or `#topic_id/element_id` (XML/DITA) is missing. | Match the target heading slug / `@id` attribute or add an explicit `{#anchor-id}` / `id="..."`. |
| `BROKEN_EXTERNAL_LINK` | Markdown, XML/DITA | `--check-external` received HTTP `>= 400`, DNS failure, TLS error, or socket timeout. | Update the URL, raise `--timeout` for slow endpoints, or verify `scope="external"` URLs include `https://`. |
| `MISSING_H1` | Markdown | First heading in the file starts deeper than `#` (`H1`). | Open the topic with a single `# Title` (`H1`) heading. |
| `MULTIPLE_H1` | Markdown | More than one `#` (`H1`) heading appears outside fenced code blocks. | Demote secondary sections to `##` (`H2`), or pass `--allow-multiple-h1` if intentional. |
| `HEADING_SKIP` | Markdown | Heading depth jumps downward by more than one level (such as `H1` → `H3` or `H2` → `H4`). | Insert the missing intermediate heading level or adjust heading depth sequentially. |
| `EMPTY_HEADING` | Markdown | Heading marker (`#`..`######`) has no visible title text. | Add descriptive heading text or delete the stray `#` line. |
| `MALFORMED_XML` | XML/DITA | XML parser encountered unclosed tags, unescaped `&`/`<`, or invalid attribute syntax. | Fix XML syntax at the reported line number before running DITA-OT builds. |
| `MISSING_XML_TITLE` | XML/DITA | `<topic>`, `<concept>`, `<task>`, `<reference>`, `<glossentry>`, or `<troubleshooting>` lacks a direct `<title>`. | Add a direct `<title>...</title>` child element to the topic root. |
| `EMPTY_XML_TITLE` | XML/DITA | `<title>` contains only whitespace and has no `conref`/`conkeyref`/`keyref` attribute. | Populate `<title>` text or supply a valid `conref`/`conkeyref` target. |

### CLI Runtime & Input Errors (`Exit Code 2`)

| Exact `stderr` Message | Cause | Resolution |
| :--- | :--- | :--- |
| `doccheck: error: scan path does not exist: '<path>'` | Directory or file passed to `doccheck scan` was not found. | Check working directory and path spelling. |
| `doccheck: error: --timeout must be greater than 0` | Zero or negative float passed to `--timeout`. | Pass a positive timeout in seconds (e.g., `--timeout 15`). |
| `doccheck: error: CSV input file not found: <path>` | File passed to `doccheck csv2table` does not exist. | Verify file path or pass `-` to read CSV rows from `stdin`. |
| `doccheck: error: CSV input is empty; at least one header row is required.` | CSV file or `stdin` stream contained zero non-blank rows. | Populate at least a comma-separated header row. |
| `doccheck: error: CSV row <N> has <X> column(s), expected <Y> to match header.` | Row `<N>` has unquoted commas or missing trailing delimiters. | Quote fields containing commas (`"a, b"`) so every row matches the header column count. |
| `doccheck: error: Alignment count (<X>) does not match CSV column count (<Y>).` | `--align` list has fewer or more entries than CSV columns. | Supply one `left`, `center`, or `right` entry per column (e.g., `--align center,left,center,left`). |
