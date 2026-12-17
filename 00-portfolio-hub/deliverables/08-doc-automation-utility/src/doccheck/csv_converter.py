"""Convert CSV tables into GitHub-Flavored Markdown or OASIS DITA 1.3 CALS XML tables."""

from __future__ import annotations

import csv
import io
import re
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

VALID_ALIGNMENTS = {"left", "center", "right"}


class CSVConversionError(ValueError):
    """Raised when CSV input or conversion arguments are invalid."""


def _sanitize_xml_id(raw_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw_id.strip())
    cleaned = cleaned.strip("_.-") or "generated_table"
    if not re.match(r"^[A-Za-z_]", cleaned):
        cleaned = f"tbl_{cleaned}"
    return cleaned


def _parse_alignments(align_spec: str | None, col_count: int) -> list[str]:
    if not align_spec:
        return ["left"] * col_count
    parts = [p.strip().lower() for p in align_spec.split(",") if p.strip()]
    for part in parts:
        if part not in VALID_ALIGNMENTS:
            raise CSVConversionError(
                f"Invalid column alignment '{part}'. Expected comma-separated values from: left, center, right."
            )
    if len(parts) != col_count:
        raise CSVConversionError(
            f"Alignment count ({len(parts)}) does not match CSV column count ({col_count})."
        )
    return parts


def parse_csv_rows(csv_text: str, *, delimiter: str = ",") -> tuple[list[str], list[list[str]]]:
    """Parse CSV text and validate a non-empty header and uniform column counts."""
    if len(delimiter) != 1:
        raise CSVConversionError("Delimiter must be a single character.")

    reader = csv.reader(io.StringIO(csv_text), delimiter=delimiter)
    rows: list[list[str]] = []
    for raw_row in reader:
        cleaned = [cell.strip() for cell in raw_row]
        # Skip completely empty or whitespace-only lines
        if not cleaned or (len(cleaned) == 1 and cleaned[0] == ""):
            continue
        rows.append(cleaned)

    if not rows:
        raise CSVConversionError("CSV input is empty; at least one header row is required.")

    header = rows[0]
    col_count = len(header)
    if col_count == 0 or all(h == "" for h in header):
        raise CSVConversionError("CSV header row contains no column names.")

    body: list[list[str]] = []
    for row_idx, row in enumerate(rows[1:], start=2):
        if len(row) != col_count:
            raise CSVConversionError(
                f"CSV row {row_idx} has {len(row)} column(s), expected {col_count} to match header."
            )
        body.append(row)

    return header, body


def _escape_md_cell(value: str) -> str:
    normalized = re.sub(r"\r?\n", "<br>", value)
    return normalized.replace("|", r"\|")


def render_markdown_table(
    header: list[str],
    rows: list[list[str]],
    alignments: list[str],
    *,
    title: str | None = None,
) -> str:
    """Render parsed CSV rows as an aligned GitHub-Flavored Markdown table."""
    esc_header = [_escape_md_cell(cell) for cell in header]
    esc_rows = [[_escape_md_cell(cell) for cell in row] for row in rows]

    widths = [max(3, len(col)) for col in esc_header]
    for row in esc_rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    def fmt_row(cells: list[str]) -> str:
        padded: list[str] = []
        for i, cell in enumerate(cells):
            align = alignments[i]
            if align == "right":
                padded.append(cell.rjust(widths[i]))
            elif align == "center":
                padded.append(cell.center(widths[i]))
            else:
                padded.append(cell.ljust(widths[i]))
        return "| " + " | ".join(padded) + " |"

    sep_cells: list[str] = []
    for i, width in enumerate(widths):
        align = alignments[i]
        if align == "center":
            sep_cells.append(":" + "-" * max(1, width - 2) + ":")
        elif align == "right":
            sep_cells.append("-" * max(2, width - 1) + ":")
        else:
            sep_cells.append(":" + "-" * max(2, width - 1))

    out_lines: list[str] = []
    if title:
        out_lines.append(f"**{title.strip()}**")
        out_lines.append("")
    out_lines.append(fmt_row(esc_header))
    out_lines.append("| " + " | ".join(sep_cells) + " |")
    for row in esc_rows:
        out_lines.append(fmt_row(row))

    return "\n".join(out_lines) + "\n"


def render_dita_table(
    header: list[str],
    rows: list[list[str]],
    alignments: list[str],
    *,
    table_id: str,
    title: str | None = None,
) -> str:
    """Render parsed CSV rows as a valid OASIS DITA 1.3 CALS XML <table> element."""
    safe_id = _sanitize_xml_id(table_id)
    col_count = len(header)

    lines: list[str] = [f'<table id={quoteattr(safe_id)} frame="all" rowsep="1" colsep="1">']
    if title:
        lines.append(f"  <title>{escape(title.strip())}</title>")

    lines.append(f'  <tgroup cols="{col_count}">')
    for idx, align in enumerate(alignments, start=1):
        lines.append(f'    <colspec colnum="{idx}" colname="col{idx}" align={quoteattr(align)}/>')

    lines.append("    <thead>")
    lines.append("      <row>")
    for idx, cell in enumerate(header, start=1):
        lines.append(f'        <entry colname="col{idx}">{escape(cell)}</entry>')
    lines.append("      </row>")
    lines.append("    </thead>")

    lines.append("    <tbody>")
    if rows:
        for row in rows:
            lines.append("      <row>")
            for idx, cell in enumerate(row, start=1):
                lines.append(f'        <entry colname="col{idx}">{escape(cell)}</entry>')
            lines.append("      </row>")
    else:
        lines.append("      <row>")
        for idx in range(1, col_count + 1):
            lines.append(f'        <entry colname="col{idx}"/>')
        lines.append("      </row>")
    lines.append("    </tbody>")
    lines.append("  </tgroup>")
    lines.append("</table>")

    return "\n".join(lines) + "\n"


def convert_csv(
    csv_text: str,
    *,
    target_format: str = "markdown",
    delimiter: str = ",",
    align_spec: str | None = None,
    title: str | None = None,
    table_id: str = "generated_table",
) -> str:
    """Convert CSV string into a Markdown or DITA 1.3 CALS XML table."""
    fmt = target_format.strip().lower()
    if fmt not in {"markdown", "dita"}:
        raise CSVConversionError(f"Unsupported output format '{target_format}'. Use 'markdown' or 'dita'.")

    header, rows = parse_csv_rows(csv_text, delimiter=delimiter)
    alignments = _parse_alignments(align_spec, len(header))

    if fmt == "markdown":
        return render_markdown_table(header, rows, alignments, title=title)
    return render_dita_table(header, rows, alignments, table_id=table_id, title=title)


def convert_csv_file(
    csv_path: Path,
    *,
    target_format: str = "markdown",
    delimiter: str = ",",
    align_spec: str | None = None,
    title: str | None = None,
    table_id: str | None = None,
) -> str:
    """Read a CSV file from disk and convert it to Markdown or DITA XML."""
    if not csv_path.is_file():
        raise CSVConversionError(f"CSV input file not found: {csv_path}")
    csv_text = csv_path.read_text(encoding="utf-8-sig")
    resolved_id = table_id or f"tbl_{csv_path.stem}"
    return convert_csv(
        csv_text,
        target_format=target_format,
        delimiter=delimiter,
        align_spec=align_spec,
        title=title,
        table_id=resolved_id,
    )
