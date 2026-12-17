"""Generate the 2x HiDPI (2400x1260, exact 1.91:1 Open Graph ratio) social
preview thumbnail (00-portfolio-hub/assets/og-card.png) in the minimal Bold
Typographic Hero Nordic Blueprint Dark layout using local headless Chrome/Edge.
"""

from __future__ import annotations

import base64
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = HUB_DIR / "assets"
PORTRAIT_PATH = ASSETS_DIR / "armen-vardanyan.jpg"
OUT_PATH = ASSETS_DIR / "og-card.png"

LOGICAL_W = 1200
LOGICAL_H = 630
SCALE = 2
TARGET_W = LOGICAL_W * SCALE
TARGET_H = LOGICAL_H * SCALE


def find_browser() -> str:
    for candidate in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if candidate and Path(candidate).exists():
            return str(candidate)
    raise FileNotFoundError("No local Chrome/Edge browser found.")


def build_html(portrait_b64: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: {LOGICAL_W}px;
      height: {LOGICAL_H}px;
      overflow: hidden;
      font-family: "Inter", "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
      -webkit-font-smoothing: antialiased;
      text-rendering: geometricPrecision;
      background-color: #0a101d;
      background-image:
        radial-gradient(56% 74% at 82% 50%, rgb(37 99 235 / 0.24), transparent 66%),
        radial-gradient(46% 54% at 10% 14%, rgb(59 130 246 / 0.12), transparent 64%);
      color: #f8fafc;
    }}

    .stage {{
      width: {LOGICAL_W}px;
      height: {LOGICAL_H}px;
      padding: 64px 74px;
      display: grid;
      grid-template-columns: 1.32fr 0.68fr;
      gap: 48px;
      align-items: center;
    }}

    .copy {{
      display: flex;
      flex-direction: column;
      gap: 28px;
      min-width: 0;
    }}

    .eyebrow {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}

    .eyebrow-bar {{
      width: 44px;
      height: 4px;
      border-radius: 999px;
      background-color: #60a5fa;
      flex: none;
    }}

    .eyebrow-text {{
      font-size: 22px;
      font-weight: 750;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: #60a5fa;
      line-height: 1;
    }}

    .name {{
      margin: 0;
      font-size: 72px;
      font-weight: 800;
      letter-spacing: -0.035em;
      line-height: 1.05;
      color: #f8fafc;
    }}

    .lead {{
      margin: 0;
      font-size: 34px;
      font-weight: 500;
      letter-spacing: -0.015em;
      line-height: 1.36;
      color: #cbd5e1;
      max-width: 650px;
    }}

    .portrait-col {{
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .portrait-orbit {{
      position: relative;
      width: 356px;
      height: 356px;
      border-radius: 50%;
      border: 2px solid #283b5e;
      background: #111b2e;
      display: grid;
      place-items: center;
      box-shadow: 0 24px 56px rgb(0 0 0 / 0.62);
    }}

    .portrait-orbit::before {{
      content: "";
      position: absolute;
      inset: -18px;
      border-radius: 50%;
      border: 2px solid rgb(96 165 250 / 0.28);
    }}

    .portrait-frame {{
      width: 296px;
      height: 296px;
      padding: 8px;
      border-radius: 50%;
      background-color: #162238;
      border: 2.5px solid rgb(96 165 250 / 0.56);
      overflow: hidden;
      display: grid;
      place-items: center;
    }}

    .portrait {{
      width: 100%;
      height: 100%;
      border-radius: 50%;
      object-fit: cover;
      object-position: center 22%;
      display: block;
    }}
  </style>
</head>
<body>
  <main class="stage">
    <section class="copy">
      <div class="eyebrow">
        <span class="eyebrow-bar"></span>
        <span class="eyebrow-text">Technical Writer</span>
      </div>
      <h1 class="name">Armen Vardanyan</h1>
      <p class="lead">Turning complex technical systems into clear documentation built for teams.</p>
    </section>

    <div class="portrait-col">
      <div class="portrait-orbit">
        <div class="portrait-frame">
          <img class="portrait" src="data:image/jpeg;base64,{portrait_b64}" alt="Armen Vardanyan">
        </div>
      </div>
    </div>
  </main>
</body>
</html>
"""


def main() -> int:
    if not PORTRAIT_PATH.is_file():
        raise FileNotFoundError(f"Portrait not found: {PORTRAIT_PATH}")

    portrait_b64 = base64.b64encode(PORTRAIT_PATH.read_bytes()).decode("ascii")
    browser = find_browser()

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        html_file = tmp_path / "og-card.html"
        html_file.write_text(build_html(portrait_b64), encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={LOGICAL_W},{LOGICAL_H}",
            f"--force-device-scale-factor={SCALE}",
            f"--screenshot={OUT_PATH}",
            html_file.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not OUT_PATH.exists():
            raise RuntimeError(f"Failed to render OG card: {res.stderr.strip()}")

    header = OUT_PATH.read_bytes()[:24]
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Output is not a valid PNG file.")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (TARGET_W, TARGET_H):
        raise RuntimeError(f"Expected {TARGET_W}x{TARGET_H} PNG, got {width}x{height}.")

    print(
        f"PASS: Rendered {OUT_PATH.relative_to(HUB_DIR)} "
        f"({width}x{height}, {OUT_PATH.stat().st_size:,} bytes)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
