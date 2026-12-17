"""Reproducible DITA-OT single-source build script for 03-dita-xml-manual.

Validates manual.ditamap and all referenced topics/conrefs/keyrefs in strict mode
against the official OASIS DITA 1.3 DTDs bundled with DITA-OT, and compiles:
  1. Styled HTML5 output folder: out/html5/
  2. Bookmarked PDF manual:      out/pdf/manual.pdf
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP_FILE = ROOT / "manual.ditamap"
CSS_FILE = ROOT / "styles" / "manual.css"
OUT_HTML5 = ROOT / "out" / "html5"
OUT_PDF = ROOT / "out" / "pdf"


def find_dita_bin() -> Path:
    tools_dir = ROOT / ".tools"
    if tools_dir.exists():
        for exe in sorted(tools_dir.glob("dita-ot-*/bin/dita.bat"), reverse=True):
            return exe
        for exe in sorted(tools_dir.glob("dita-ot-*/bin/dita"), reverse=True):
            return exe
    sys_dita = shutil.which("dita")
    if sys_dita:
        return Path(sys_dita)
    raise FileNotFoundError(
        "DITA-OT not found in .tools/dita-ot-*/bin/ or system PATH."
    )


def run_dita(dita_bin: Path, args: list[str], label: str) -> None:
    cmd = [str(dita_bin), *args]
    print(f"\n=== Running DITA-OT ({label}) ===")
    print("Command:", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    if res.stdout.strip():
        print(res.stdout.strip())
    if res.stderr.strip():
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        raise RuntimeError(f"DITA-OT {label} build failed with exit code {res.returncode}")
    print(f"PASS: DITA-OT {label} build completed with exit code 0.")


def enhance_html5_outputs(html5_dir: Path) -> None:
    """Inject mobile viewport meta, depth-aware portal topbar, and author footer
    across all DITA-OT generated HTML5 pages without altering semantic topic markup.
    """
    viewport_tag = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    count = 0
    for html_file in sorted(html5_dir.rglob("*.html")):
        rel_parts = html_file.relative_to(html5_dir).parts
        depth = len(rel_parts) - 1
        prefix = "../" * depth
        index_href = f"{prefix}index.html" if depth else "./index.html"
        pdf_href = f"{'../' * (depth + 1)}pdf/manual.pdf"

        topbar = (
            f'\n<header class="dita-topbar">'
            f'<a class="dita-topbar-brand" href="{index_href}">'
            f'<span>Raspberry Pi Headless Server Manual</span>'
            f'<span class="dita-topbar-badge">OASIS DITA 1.3</span>'
            f'</a>'
            f'<div class="dita-topbar-actions">'
            f'<a class="dita-topbar-btn" href="{index_href}">Contents</a>'
            f'<a class="dita-topbar-btn dita-topbar-btn-primary" href="{pdf_href}" target="_blank" rel="noopener noreferrer">Open Bookmarked PDF</a>'
            f'</div>'
            f'</header>\n'
        )
        footer = (
            '\n<footer class="dita-footer">'
            '<span>Authored by Armen Vardanyan · Single-Sourced OASIS DITA 1.3 Manual</span>'
            '<span>Compiled with DITA-OT 4.4.2 (strict DTD validation)</span>'
            '</footer>\n'
        )

        text = html_file.read_text(encoding="utf-8")
        if 'name="viewport"' not in text:
            text = text.replace('<meta charset="UTF-8">', f'<meta charset="UTF-8">{viewport_tag}', 1)
        if 'class="dita-topbar"' not in text:
            text = re.sub(r"(<body\b[^>]*>)", r"\1" + topbar, text, count=1)
        if 'class="dita-footer"' not in text:
            text = text.replace("</body>", f"{footer}</body>", 1)
        html_file.write_text(text, encoding="utf-8")
        count += 1
    print(f"PASS: Enhanced {count} compiled HTML5 pages with viewport meta, topbar, and PDF links.")


def main() -> int:
    dita_bin = find_dita_bin()
    print(f"Using DITA-OT executable: {dita_bin}")

    # Clean output folders for reproducible builds
    for out_dir in (OUT_HTML5, OUT_PDF):
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_html, tempfile.TemporaryDirectory() as tmp_pdf:
        # 1. Strict DTD validation + styled HTML5 build
        run_dita(
            dita_bin,
            [
                f"--input={MAP_FILE}",
                "--format=html5",
                f"--output={OUT_HTML5}",
                f"--temp={tmp_html}",
                "--processing-mode=strict",
                f"--args.css={CSS_FILE}",
                "--args.copycss=yes",
                "--nav-toc=full",
            ],
            label="HTML5 (strict OASIS DITA 1.3 validation)",
        )
        enhance_html5_outputs(OUT_HTML5)

        # 2. Strict DTD validation + bookmarked Apache FOP PDF build
        run_dita(
            dita_bin,
            [
                f"--input={MAP_FILE}",
                "--format=pdf",
                f"--output={OUT_PDF}",
                f"--temp={tmp_pdf}",
                "--processing-mode=strict",
            ],
            label="PDF (Apache FOP with native PDF bookmarks)",
        )

    print("\nALL DITA-OT STRICT VALIDATION AND SINGLE-SOURCE BUILDS SUCCEEDED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
