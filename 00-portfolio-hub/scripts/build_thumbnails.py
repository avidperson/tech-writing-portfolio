"""Generate authentic, visually unified 640x400 (16:10) Light Editorial thumbnails
for all 11 bundled portfolio deliverables into 00-portfolio-hub/assets/thumbnails/.

Uses an ephemeral in-memory Light-Mode HTTP proxy during headless Chrome capture
so OS dark-mode settings never create a jarring mix of dark and light thumbnails.
"""

from __future__ import annotations

import functools
import http.server
import mimetypes
import re
import shutil
import socketserver
import subprocess
import threading
from pathlib import Path
from urllib.parse import unquote

import pymupdf

HUB_DIR = Path(__file__).resolve().parent.parent
DELIV_DIR = HUB_DIR / "deliverables"
THUMB_DIR = HUB_DIR / "assets" / "thumbnails"

TARGET_W = 640
TARGET_H = 400


class LightModeCaptureHandler(http.server.BaseHTTPRequestHandler):
    """Serve 00-portfolio-hub/ files while forcing light color scheme in-flight
    strictly for deterministic thumbnail captures (modifies zero files on disk).
    """

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def do_GET(self) -> None:
        rel = unquote(self.path.split("?", 1)[0].split("#", 1)[0]).lstrip("/")
        fpath = (HUB_DIR / rel).resolve()
        if not fpath.is_file() or not str(fpath).startswith(str(HUB_DIR.resolve())):
            self.send_error(404)
            return

        ctype, _ = mimetypes.guess_type(str(fpath))
        ctype = ctype or "application/octet-stream"
        data = fpath.read_bytes()

        if fpath.suffix.lower() in (".html", ".css"):
            txt = data.decode("utf-8", errors="ignore")
            # Neutralize dark-mode media queries & light-dark() OS dark scheme in-flight
            txt = re.sub(
                r"prefers-color-scheme\s*:\s*dark",
                "prefers-color-scheme: __disabled__",
                txt,
                flags=re.IGNORECASE,
            )
            txt = re.sub(
                r"color-scheme\s*:\s*light\s+dark",
                "color-scheme: light",
                txt,
                flags=re.IGNORECASE,
            )
            if fpath.suffix.lower() == ".html":
                # Force light color-scheme meta & MkDocs Material default light palette
                txt = txt.replace('content="light dark"', 'content="light"')
                txt = txt.replace('data-md-color-scheme="slate"', 'data-md-color-scheme="default"')
                # For DITA topic thumbnail, hide top breadcrumb/nav card so heading + warning appear right at top
                if "t-harden-ssh-firewall.html" in fpath.name:
                    txt = txt.replace("</head>", "<style>nav.toc{display:none!important;} body{padding-top:14px!important;}</style></head>")
            data = txt.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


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


def resize_cover_to_target(src_png: Path, out_png: Path, focus_top: bool = True) -> None:
    """Fit a rendered image into exact 640x400 via PyMuPDF without distortion."""
    img_doc = pymupdf.open(str(src_png))
    src_rect = img_doc[0].rect
    pdf = pymupdf.open()
    page = pdf.new_page(width=TARGET_W, height=TARGET_H)

    scale = max(TARGET_W / src_rect.width, TARGET_H / src_rect.height)
    draw_w = src_rect.width * scale
    draw_h = src_rect.height * scale
    x0 = (TARGET_W - draw_w) / 2.0
    y0 = 0.0 if focus_top else (TARGET_H - draw_h) / 2.0
    dest = pymupdf.Rect(x0, y0, x0 + draw_w, y0 + draw_h)
    page.insert_image(dest, filename=str(src_png))

    pix = page.get_pixmap(matrix=pymupdf.Matrix(1.0, 1.0), alpha=False)
    pix.save(str(out_png))
    pdf.close()
    img_doc.close()


def render_html_thumb(browser: str, base_url: str, rel_url: str, out_png: Path) -> None:
    tmp_png = THUMB_DIR / f"_tmp_{out_png.name}"
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--window-size=1120,700",
        "--force-device-scale-factor=1.25",
        f"--screenshot={tmp_png}",
        f"{base_url}{rel_url.lstrip('./')}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not tmp_png.exists():
        raise RuntimeError(f"Failed screenshot for {rel_url}: {res.stderr.strip()}")
    resize_cover_to_target(tmp_png, out_png, focus_top=True)
    tmp_png.unlink(missing_ok=True)


def render_pdf_crop_thumb(pdf_path: Path, page_idx: int, clip_fracs: tuple[float, float, float, float], out_png: Path) -> None:
    doc = pymupdf.open(str(pdf_path))
    page = doc[page_idx]
    r = page.rect
    clip = pymupdf.Rect(
        r.x0 + r.width * clip_fracs[0],
        r.y0 + r.height * clip_fracs[1],
        r.x0 + r.width * clip_fracs[2],
        r.y0 + r.height * clip_fracs[3],
    )
    tmp_png = THUMB_DIR / f"_tmp_{out_png.name}"
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2.2, 2.2), clip=clip, alpha=False)
    pix.save(str(tmp_png))
    doc.close()
    resize_cover_to_target(tmp_png, out_png, focus_top=True)
    tmp_png.unlink(missing_ok=True)


def render_image_fit_thumb(img_path: Path, out_png: Path) -> None:
    """Contain a crisp diagram PNG on a clean white canvas at exact 640x400."""
    img_doc = pymupdf.open(str(img_path))
    src_rect = img_doc[0].rect
    pdf = pymupdf.open()
    page = pdf.new_page(width=TARGET_W, height=TARGET_H)
    pad = 10.0
    scale = min((TARGET_W - 2 * pad) / src_rect.width, (TARGET_H - 2 * pad) / src_rect.height)
    dw = src_rect.width * scale
    dh = src_rect.height * scale
    x0 = (TARGET_W - dw) / 2.0
    y0 = (TARGET_H - dh) / 2.0
    page.insert_image(pymupdf.Rect(x0, y0, x0 + dw, y0 + dh), filename=str(img_path))
    pix = page.get_pixmap(matrix=pymupdf.Matrix(1.0, 1.0), alpha=False)
    pix.save(str(out_png))
    pdf.close()
    img_doc.close()


def main() -> int:
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()

    httpd = socketserver.TCPServer(("127.0.0.1", 0), LightModeCaptureHandler)
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}/"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    try:
        html_targets = [
            ("01-docs-as-code-portal.png", "deliverables/01-docs-as-code-portal/index.html"),
            ("02-rest-api-reference.png", "deliverables/02-rest-api-reference/index.html"),
            # Capture rich styled DITA task topic (warnings + commands) instead of sparse TOC
            ("03-dita-xml-manual.png", "deliverables/03-dita-xml-manual/html5/topics/tasks/t-harden-ssh-firewall.html"),
            ("06-release-notes-series.png", "deliverables/06-release-notes-series/html/index.html"),
            ("08-doc-automation-utility.png", "deliverables/08-doc-automation-utility/index.html"),
            ("09-ai-draft-audit.png", "deliverables/09-ai-draft-audit/report/audit-comparison.html"),
            ("11-open-source-pr-package.png", "deliverables/11-open-source-pr-package/html/open-source-contributions.html"),
        ]
        for fname, rel in html_targets:
            out = THUMB_DIR / fname
            render_html_thumb(browser, base_url, rel, out)
            print(f"PASS: Rendered {out.relative_to(HUB_DIR)} ({out.stat().st_size:,} bytes)")

        render_pdf_crop_thumb(
            DELIV_DIR / "04-before-after-manual-overhaul/comparison-showcase/before-after-comparison.pdf",
            0,
            (0.02, 0.02, 0.98, 0.50),
            THUMB_DIR / "04-before-after-manual-overhaul.png",
        )
        print(f"PASS: Rendered assets/thumbnails/04-before-after-manual-overhaul.png ({(THUMB_DIR / '04-before-after-manual-overhaul.png').stat().st_size:,} bytes)")

        render_image_fit_thumb(
            DELIV_DIR / "05-visual-architecture-pack/diagrams/png/01-system-architecture.png",
            THUMB_DIR / "05-visual-architecture-pack.png",
        )
        print(f"PASS: Rendered assets/thumbnails/05-visual-architecture-pack.png ({(THUMB_DIR / '05-visual-architecture-pack.png').stat().st_size:,} bytes)")

        render_pdf_crop_thumb(
            DELIV_DIR / "07-compliance-sop-playbook/diagrams/doc-release-lifecycle-flowchart.pdf",
            0,
            (0.02, 0.02, 0.98, 0.56),
            THUMB_DIR / "07-compliance-sop-playbook.png",
        )
        print(f"PASS: Rendered assets/thumbnails/07-compliance-sop-playbook.png ({(THUMB_DIR / '07-compliance-sop-playbook.png').stat().st_size:,} bytes)")

        render_image_fit_thumb(
            DELIV_DIR / "10-in-app-microcopy-pack/mockups/png/03-error-recovery-alerts.png",
            THUMB_DIR / "10-in-app-microcopy-pack.png",
        )
        print(f"PASS: Rendered assets/thumbnails/10-in-app-microcopy-pack.png ({(THUMB_DIR / '10-in-app-microcopy-pack.png').stat().st_size:,} bytes)")
    finally:
        httpd.shutdown()
        httpd.server_close()

    print("\nPASS: Generated all 11 unified Light Editorial 640x400 thumbnails.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
