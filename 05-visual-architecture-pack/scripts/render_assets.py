#!/usr/bin/env python3
"""
Render crisp PNG previews of all 3 SVG vector diagrams and compile the print-ready
2-page Quick-Start Reference Card PDF using local Chrome or Edge headless.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = PROJECT_ROOT / "diagrams" / "svg"
PNG_DIR = PROJECT_ROOT / "diagrams" / "png"
CARD_HTML = PROJECT_ROOT / "reference-card" / "quick-start-reference-card.html"
CARD_PDF = PROJECT_ROOT / "reference-card" / "quick-start-reference-card.pdf"

DIAGRAM_SPECS = [
    ("01-system-architecture.svg", "01-system-architecture.png", 1000, 580),
    ("02-sync-discovery-pipeline.svg", "02-sync-discovery-pipeline.png", 1000, 560),
    ("03-conflict-decision-tree.svg", "03-conflict-decision-tree.png", 1000, 580),
]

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
    raise FileNotFoundError("No Chromium/Chrome/Edge executable found.")


def render_pngs(browser: Path) -> None:
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        for svg_name, png_name, width, height in DIAGRAM_SPECS:
            svg_file = SVG_DIR / svg_name
            png_file = PNG_DIR / png_name
            svg_markup = svg_file.read_text(encoding="utf-8")

            wrapper_html = tmp_path / f"{svg_file.stem}.html"
            wrapper_html.write_text(
                f"<!doctype html><html><head><meta charset='utf-8'>"
                f"<style>html,body{{margin:0;padding:0;overflow:hidden;background:#ffffff;width:{width}px;height:{height}px;}}"
                f"svg{{display:block;width:{width}px;height:{height}px;}}</style>"
                f"</head><body>{svg_markup}</body></html>",
                encoding="utf-8",
            )

            cmd = [
                str(browser),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--force-device-scale-factor=2",
                f"--window-size={width},{height}",
                f"--screenshot={png_file.resolve()}",
                wrapper_html.resolve().as_uri(),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode != 0 or not png_file.is_file():
                raise RuntimeError(f"Failed rendering {png_name}: {proc.stderr}")
            print(f"PASS: Rendered diagrams/png/{png_name} ({png_file.stat().st_size:,} bytes)")


def render_pdf(browser: Path) -> None:
    if not CARD_HTML.is_file():
        print("INFO: reference-card/quick-start-reference-card.html not present yet; skipping PDF step.")
        return
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={CARD_PDF.resolve()}",
        CARD_HTML.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not CARD_PDF.is_file():
        raise RuntimeError(f"Failed rendering PDF: {proc.stderr}")
    print(f"PASS: Compiled reference-card/quick-start-reference-card.pdf ({CARD_PDF.stat().st_size:,} bytes)")


def main() -> int:
    browser = find_browser()
    render_pngs(browser)
    if "--png-only" not in sys.argv:
        render_pdf(browser)
    return 0


if __name__ == "__main__":
    sys.exit(main())
