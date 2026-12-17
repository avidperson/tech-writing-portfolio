"""Render 2x high-DPI PNG previews of the 3 annotated Syncthing UI mockups
and compile the static HTML showcase into a print-ready PDF via local Chromium.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "mockups" / "svg"
PNG_DIR = ROOT / "mockups" / "png"
SHOWCASE_HTML = ROOT / "showcase" / "index.html"
SHOWCASE_PDF = ROOT / "showcase" / "in-app-microcopy-pack.pdf"

MOCKUPS = [
    ("01-dashboard-empty-states.svg", 1040, 620),
    ("02-edit-folder-tooltips.svg", 1040, 620),
    ("03-error-recovery-alerts.svg", 1040, 660),
]


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chrome"),
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    raise FileNotFoundError("No local Chrome/Edge/Chromium executable found.")


def render_png(browser: str, svg_path: Path, png_path: Path, width: int, height: int) -> None:
    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html, body {{ margin: 0; padding: 0; width: {width}px; height: {height}px; overflow: hidden; background: transparent; }}
img {{ display: block; width: {width}px; height: {height}px; }}
</style></head><body><img src="{svg_path.as_uri()}" alt=""></body></html>"""
    with tempfile.TemporaryDirectory() as tmp:
        wrapper = Path(tmp) / "wrap.html"
        wrapper.write_text(html, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            wrapper.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(f"Failed rendering {png_path.name}: {res.stderr.strip()}")


LIVE_BASE_URL = "https://avidperson.github.io/tech-writing-portfolio/deliverables/10-in-app-microcopy-pack/"


def render_pdf(browser: str, html_path: Path, pdf_path: Path) -> None:
    src_html = html_path.read_text(encoding="utf-8")
    print_html = src_html.replace('href="../', f'href="{LIVE_BASE_URL}').replace(
        'href="./in-app-microcopy-pack.pdf"',
        f'href="{LIVE_BASE_URL}showcase/in-app-microcopy-pack.pdf"',
    )
    tmp_html = html_path.with_name("_print_tmp.html")
    tmp_html.write_text(print_html, encoding="utf-8")
    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            tmp_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not pdf_path.exists():
            raise RuntimeError(f"Failed compiling {pdf_path.name}: {res.stderr.strip()}")
    finally:
        if tmp_html.exists():
            tmp_html.unlink()


def main() -> int:
    browser = find_browser()
    PNG_DIR.mkdir(parents=True, exist_ok=True)

    for svg_name, width, height in MOCKUPS:
        svg_path = SVG_DIR / svg_name
        png_path = PNG_DIR / svg_name.replace(".svg", ".png")
        render_png(browser, svg_path, png_path, width, height)
        print(f"PASS: Rendered {png_path.relative_to(ROOT)} ({png_path.stat().st_size:,} bytes)")

    if SHOWCASE_HTML.exists() and "--pngs-only" not in sys.argv:
        render_pdf(browser, SHOWCASE_HTML, SHOWCASE_PDF)
        print(f"PASS: Compiled {SHOWCASE_PDF.relative_to(ROOT)} ({SHOWCASE_PDF.stat().st_size:,} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
