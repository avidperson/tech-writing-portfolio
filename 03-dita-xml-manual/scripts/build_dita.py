"""Reproducible DITA-OT single-source build script for 03-dita-xml-manual.

Validates manual.ditamap and all referenced topics/conrefs/keyrefs in strict mode
against the official OASIS DITA 1.3 DTDs bundled with DITA-OT, and compiles:
  1. Styled HTML5 output folder: out/html5/
  2. Bookmarked PDF manual:      out/pdf/manual.pdf
"""

from __future__ import annotations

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
                "--nav-toc=partial",
            ],
            label="HTML5 (strict OASIS DITA 1.3 validation)",
        )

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
