"""End-to-end CLI tests covering exit codes, JSON/text output, and error messages."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from doccheck.cli import main

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_cli_scan_clean_directory_returns_zero_and_json_report(tmp_path: Path) -> None:
    out_json = tmp_path / "report.json"
    rc = main(
        [
            "scan",
            str(PROJECT_ROOT / "samples" / "clean-docs"),
            "--format",
            "json",
            "--output",
            str(out_json),
        ]
    )
    assert rc == 0
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["status"] == "PASS"
    assert payload["summary"]["issues_found"] == 0


def test_cli_scan_defective_directory_returns_exit_code_1(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["scan", str(PROJECT_ROOT / "samples" / "defective-docs")])
    assert rc == 1
    captured = capsys.readouterr()
    assert "Result: FAIL (7 issue(s) found)" in captured.out


def test_cli_scan_missing_path_returns_exit_code_2(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["scan", str(PROJECT_ROOT / "samples" / "does-not-exist")])
    assert rc == 2
    captured = capsys.readouterr()
    assert "scan path does not exist" in captured.err


def test_cli_csv2table_writes_markdown_and_dita_files(tmp_path: Path) -> None:
    sample_csv = PROJECT_ROOT / "samples" / "tables" / "cli-exit-codes.csv"
    md_out = tmp_path / "table.md"
    dita_out = tmp_path / "table.dita"

    assert main(["csv2table", str(sample_csv), "--to", "markdown", "-o", str(md_out)]) == 0
    assert main(["csv2table", str(sample_csv), "--to", "dita", "--title", "Exit Codes", "-o", str(dita_out)]) == 0

    assert "| Exit Code |" in md_out.read_text(encoding="utf-8")
    assert "<tgroup cols=\"4\">" in dita_out.read_text(encoding="utf-8")


def test_cli_csv2table_missing_file_returns_exit_code_2(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["csv2table", "missing-table.csv"])
    assert rc == 2
    captured = capsys.readouterr()
    assert "CSV input file not found" in captured.err


def test_cli_exclude_flag_filters_matching_files() -> None:
    rc = main(
        [
            "scan",
            str(PROJECT_ROOT / "samples" / "defective-docs"),
            "--exclude",
            "*.md",
            "--exclude",
            "*.dita",
        ]
    )
    assert rc == 0

