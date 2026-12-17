#!/usr/bin/env python3
"""
Compile report/audit-comparison.html into a print-ready vector PDF (report/audit-comparison.pdf)
using local Google Chrome or Microsoft Edge headless rendering, and audit project deliverables.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
HTML_REPORT = PROJECT_ROOT / "report" / "audit-comparison.html"
PDF_REPORT = PROJECT_ROOT / "report" / "audit-comparison.pdf"

BROWSER_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def find_browser() -> Path:
    for candidate in BROWSER_CANDIDATES:
        if candidate.is_file():
            return candidate
    for cmd_name in ("google-chrome", "chromium", "chromium-browser", "msedge"):
        found = shutil.which(cmd_name)
        if found:
            return Path(found)
    raise FileNotFoundError("No Chromium/Chrome/Edge executable found for headless PDF generation.")


def main() -> int:
    if not HTML_REPORT.is_file():
        print(f"ERROR: Missing HTML report: {HTML_REPORT}", file=sys.stderr)
        return 1

    browser = find_browser()
    live_base = "https://avidperson.github.io/tech-writing-portfolio/deliverables/09-ai-draft-audit/"
    src_html = HTML_REPORT.read_text(encoding="utf-8")
    print_html = src_html.replace('href="../', f'href="{live_base}').replace(
        'href="./audit-comparison.pdf"',
        f'href="{live_base}report/audit-comparison.pdf"',
    )
    tmp_html = HTML_REPORT.with_name("_print_tmp.html")
    tmp_html.write_text(print_html, encoding="utf-8")
    try:
        file_url = tmp_html.resolve().as_uri()
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={PDF_REPORT.resolve()}",
            file_url,
        ]
        print(f"Rendering PDF using {browser.name}...")
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            return proc.returncode
    finally:
        if tmp_html.exists():
            tmp_html.unlink()

    if not PDF_REPORT.is_file() or PDF_REPORT.stat().st_size < 10_000:
        print(f"ERROR: PDF generation produced missing or unexpectedly small file: {PDF_REPORT}", file=sys.stderr)
        return 1

    header = PDF_REPORT.read_bytes()[:8]
    if not header.startswith(b"%PDF-"):
        print(f"ERROR: Output does not start with %PDF- signature: {header!r}", file=sys.stderr)
        return 1

    print(f"PASS: Compiled {PDF_REPORT.relative_to(PROJECT_ROOT)} ({PDF_REPORT.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
