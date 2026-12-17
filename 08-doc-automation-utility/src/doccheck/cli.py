"""Command-line interface for doccheck."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .csv_converter import CSVConversionError, convert_csv, convert_csv_file
from .scanner import scan_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="doccheck",
        description=(
            "Audit Markdown and XML/DITA documentation for broken links and heading "
            "hierarchy defects, or convert CSV files into Markdown and DITA CALS tables."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"doccheck {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True, metavar="{scan,csv2table}")

    # Subcommand 1: doccheck scan
    scan_parser = subparsers.add_parser(
        "scan",
        help="Scan Markdown and XML/DITA directories or files for link and heading issues.",
        description=(
            "Recursively scan Markdown (.md, .markdown) and XML/DITA (.xml, .dita, .ditamap) "
            "files for broken internal/external links, missing anchors, malformed XML, and "
            "heading hierarchy skips."
        ),
    )
    scan_parser.add_argument(
        "path",
        help="Target directory or file path to scan.",
    )
    scan_parser.add_argument(
        "--check-external",
        action="store_true",
        help="Probe external http:// and https:// URLs over the network (disabled by default).",
    )
    scan_parser.add_argument(
        "--timeout",
        type=float,
        default=10.0,
        metavar="SECONDS",
        help="HTTP request timeout in seconds when --check-external is enabled (default: 10.0).",
    )
    scan_parser.add_argument(
        "--max-workers",
        type=int,
        default=4,
        metavar="N",
        help="Concurrent worker threads for external URL checks (default: 4).",
    )
    scan_parser.add_argument(
        "--allow-multiple-h1",
        action="store_true",
        help="Permit multiple top-level H1 headings inside a single Markdown file.",
    )
    scan_parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="Glob pattern to exclude from scanning (repeatable, e.g. --exclude 'drafts/*').",
    )
    scan_parser.add_argument(
        "--no-default-excludes",
        action="store_true",
        help="Disable built-in exclusions (.git, .venv, node_modules, site, dist, build).",
    )
    scan_parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        dest="output_format",
        help="Report serialization format: 'text' (default) or 'json'.",
    )
    scan_parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write scan report to FILE instead of standard output.",
    )

    # Subcommand 2: doccheck csv2table
    csv_parser = subparsers.add_parser(
        "csv2table",
        help="Convert a CSV file into a Markdown table or OASIS DITA 1.3 CALS XML <table>.",
        description=(
            "Transform a CSV file (or '-' for standard input) into an aligned GitHub-Flavored "
            "Markdown table or a well-formed OASIS DITA 1.3 CALS XML <table>."
        ),
    )
    csv_parser.add_argument(
        "csv_file",
        help="Path to the input CSV file, or '-' to read from stdin.",
    )
    csv_parser.add_argument(
        "-t",
        "--to",
        choices=("markdown", "dita"),
        default="markdown",
        dest="target_format",
        help="Target table markup format: 'markdown' (default) or 'dita'.",
    )
    csv_parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write generated table markup to FILE instead of standard output.",
    )
    csv_parser.add_argument(
        "--delimiter",
        default=",",
        metavar="CHAR",
        help="Single-character CSV field delimiter (default: ',').",
    )
    csv_parser.add_argument(
        "--align",
        metavar="LIST",
        help="Comma-separated column alignments matching column count (left,center,right).",
    )
    csv_parser.add_argument(
        "--title",
        metavar="TEXT",
        help="Optional table title (<title> in DITA XML, bold caption above Markdown table).",
    )
    csv_parser.add_argument(
        "--table-id",
        metavar="ID",
        help="Explicit XML id attribute for DITA <table> output (defaults to 'tbl_<filename>').",
    )

    return parser


def _write_output(content: str, output_path: str | None) -> int:
    if not output_path:
        sys.stdout.write(content)
        return 0
    dest = Path(output_path)
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
    except OSError as exc:
        sys.stderr.write(f"doccheck: error: unable to write output file '{output_path}': {exc}\n")
        return 2
    return 0


def _handle_scan(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.exists():
        sys.stderr.write(f"doccheck: error: scan path does not exist: '{args.path}'\n")
        return 2
    if args.timeout <= 0:
        sys.stderr.write("doccheck: error: --timeout must be greater than 0\n")
        return 2
    if args.max_workers < 1:
        sys.stderr.write("doccheck: error: --max-workers must be at least 1\n")
        return 2

    report = scan_paths(
        target,
        check_external=args.check_external,
        timeout=args.timeout,
        max_workers=args.max_workers,
        allow_multiple_h1=args.allow_multiple_h1,
        exclude_globs=args.exclude,
        use_default_excludes=not args.no_default_excludes,
    )

    rendered = report.format_json() if args.output_format == "json" else report.format_text()
    write_rc = _write_output(rendered, args.output)
    if write_rc != 0:
        return write_rc

    return 0 if report.passed else 1


def _handle_csv2table(args: argparse.Namespace) -> int:
    try:
        if args.csv_file == "-":
            raw_csv = sys.stdin.read()
            rendered = convert_csv(
                raw_csv,
                target_format=args.target_format,
                delimiter=args.delimiter,
                align_spec=args.align,
                title=args.title,
                table_id=args.table_id or "tbl_stdin",
            )
        else:
            rendered = convert_csv_file(
                Path(args.csv_file),
                target_format=args.target_format,
                delimiter=args.delimiter,
                align_spec=args.align,
                title=args.title,
                table_id=args.table_id,
            )
    except (CSVConversionError, OSError) as exc:
        sys.stderr.write(f"doccheck: error: {exc}\n")
        return 2

    return _write_output(rendered, args.output)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        return _handle_scan(args)
    if args.command == "csv2table":
        return _handle_csv2table(args)

    parser.print_help()
    return 2
