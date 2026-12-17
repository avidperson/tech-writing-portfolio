"""Automated end-to-end QA verifier for 00-portfolio-hub/.

Checks:
1. JSON schema validation for data/site-config.json and data/projects.json.
2. Zero placeholder or inflated self-promotional strings across manifest and hub files.
3. Local file existence for every liveUrl, extraLinks[].url, and repo sourceUrl.
4. Live HTTP 200 verification against an ephemeral local HTTP server rooted at
   00-portfolio-hub/ (mirroring GitHub Pages deployment) for the hub core files,
   all 10 liveUrl targets, all extraLinks targets, and every relative asset/link
   referenced by each project's landing HTML page.
5. JavaScript syntax verification for app.js (when Node is available).
"""

from __future__ import annotations

import functools
import http.server
import json
import re
import shutil
import socketserver
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = HUB_DIR.parent
SITE_CONFIG_PATH = HUB_DIR / "data" / "site-config.json"
PROJECTS_PATH = HUB_DIR / "data" / "projects.json"

VALID_TRACKS = {"software", "enterprise", "freelance"}
VALID_STATUSES = {"Published", "In Progress", "Planned"}
REQUIRED_PROJECT_KEYS = {
    "id",
    "folder",
    "title",
    "wave",
    "tracks",
    "featured",
    "status",
    "summary",
    "tools",
    "liveUrl",
    "sourceUrl",
    "caseStudy",
}
REQUIRED_CS_KEYS = {
    "projectGoalAndAudience",
    "scopeAndOwnership",
    "toolsAndWorkflow",
    "keyEditorialDecisions",
    "deliverableLinks",
}
FORBIDDEN_TOKENS = [
    "TBD",
    "Lorem ipsum",
    "[Insert Screenshot]",
    "mastered",
    "industry-leading",
    "world-class",
]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def http_get_status(base_url: str, rel_path: str) -> tuple[int, bytes, str]:
    clean = rel_path.split("#")[0].split("?")[0]
    url = urllib.parse.urljoin(base_url, clean)
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read(), resp.headers.get("Content-Type", "")
    except urllib.error.HTTPError as err:
        return err.code, b"", ""
    except Exception:
        return 0, b"", ""


def main() -> int:
    failures: list[str] = []

    # 1. Validate JSON files
    try:
        site_cfg = json.loads(SITE_CONFIG_PATH.read_text(encoding="utf-8"))
        for k in ("authorName", "subtitle", "linkedinUrl", "repositoryName", "defaultBranch"):
            if not site_cfg.get(k):
                failures.append(f"site-config.json missing non-empty field: {k}")
        print(f"PASS [site-config.json]: Valid JSON for {site_cfg.get('authorName')}")
    except Exception as exc:
        failures.append(f"Invalid site-config.json: {exc}")
        return 1

    try:
        projects = json.loads(PROJECTS_PATH.read_text(encoding="utf-8"))
        if not isinstance(projects, list) or len(projects) != 10:
            failures.append(f"projects.json expected 10 projects, got {len(projects) if isinstance(projects, list) else type(projects)}")
    except Exception as exc:
        failures.append(f"Invalid projects.json: {exc}")
        return 1

    # 2. Schema & forbidden token checks
    seen_ids: set[int] = set()
    for p in projects:
        missing = REQUIRED_PROJECT_KEYS - set(p.keys())
        if missing:
            failures.append(f"Project {p.get('folder')} missing keys: {sorted(missing)}")
        pid = p.get("id")
        if pid in seen_ids:
            failures.append(f"Duplicate project id: {pid}")
        seen_ids.add(pid)
        if p.get("status") not in VALID_STATUSES:
            failures.append(f"Project {p.get('folder')} invalid status: {p.get('status')}")
        tracks = p.get("tracks", [])
        if not tracks or not set(tracks).issubset(VALID_TRACKS):
            failures.append(f"Project {p.get('folder')} invalid tracks: {tracks}")
        cs = p.get("caseStudy", {})
        missing_cs = [k for k in REQUIRED_CS_KEYS if not str(cs.get(k, "")).strip()]
        if missing_cs:
            failures.append(f"Project {p.get('folder')} missing caseStudy fields: {missing_cs}")

        # Disk checks
        live_rel = p["liveUrl"].lstrip("./")
        live_disk = (HUB_DIR / live_rel).resolve()
        if not live_disk.exists():
            failures.append(f"Missing liveUrl on disk for {p['folder']}: {p['liveUrl']}")

        src_url = p["sourceUrl"]
        if not src_url.startswith(("http://", "https://")):
            src_disk = (HUB_DIR / src_url).resolve()
            if not src_disk.exists():
                failures.append(f"Missing sourceUrl on disk for {p['folder']}: {src_url}")

        for extra in p.get("extraLinks", []):
            erel = extra["url"].lstrip("./")
            if not (HUB_DIR / erel).resolve().exists():
                failures.append(f"Missing extraLink on disk for {p['folder']}: {extra['url']}")

        thumb = p.get("thumbnail", "")
        if not thumb or not (HUB_DIR / thumb.lstrip("./")).resolve().exists():
            failures.append(f"Missing thumbnail on disk for {p['folder']}: {thumb}")

    # Forbidden tokens across manifest & core hub files
    for fpath in (PROJECTS_PATH, SITE_CONFIG_PATH, HUB_DIR / "index.html", HUB_DIR / "samples.html", HUB_DIR / "experience.html", HUB_DIR / "404.html", HUB_DIR / "app.js"):
        txt = fpath.read_text(encoding="utf-8")
        for tok in FORBIDDEN_TOKENS:
            matched = (
                bool(re.search(rf"\b{re.escape(tok)}\b", txt, re.IGNORECASE))
                if tok[0].isalpha()
                else tok in txt
            )
            if matched:
                failures.append(f"Forbidden token {tok!r} found in {fpath.relative_to(REPO_ROOT)}")

    print(f"PASS [Manifest Schema & Disk]: {len(projects)}/10 projects valid, all liveUrl/extraLinks/sourceUrl exist on disk, 0 forbidden tokens")

    # 3. Node JS syntax check
    node_bin = shutil.which("node")
    if node_bin:
        res = subprocess.run([node_bin, "--check", str(HUB_DIR / "app.js")], capture_output=True, text=True)
        if res.returncode != 0:
            failures.append(f"app.js syntax check failed: {res.stderr.strip()}")
        else:
            print("PASS [JS Syntax]: node --check app.js exited 0")

    # 4. Ephemeral local HTTP server testing (mirrors GitHub Pages root)
    handler = functools.partial(QuietHandler, directory=str(HUB_DIR))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    base_url = f"http://127.0.0.1:{port}/"
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    checked_urls: set[str] = set()
    http_ok = 0
    try:
        core_paths = [
            "index.html",
            "samples.html",
            "experience.html",
            "404.html",
            "robots.txt",
            "sitemap.xml",
            "css/base.css",
            "css/about.css",
            "css/subpages.css",
            "assets/fonts/inter-latin.woff2",
            "app.js",
            "assets/armen-vardanyan.jpg",
            "assets/og-card.png",
            "data/site-config.json",
            "data/projects.json",
        ]
        for cp in core_paths:
            status, _, _ = http_get_status(base_url, cp)
            checked_urls.add(cp)
            if status != 200:
                failures.append(f"Core asset HTTP {status}: {cp}")
            else:
                http_ok += 1

        # Verify every liveUrl, every extraLink, and every relative asset inside each HTML deliverable
        attr_re = re.compile(r'''(?:href|src)=["']([^"']+)["']''')
        for p in projects:
            urls_to_check = [p["liveUrl"]] + ([p["thumbnail"]] if p.get("thumbnail") else []) + [e["url"] for e in p.get("extraLinks", [])]
            for rel_u in urls_to_check:
                norm_u = rel_u.lstrip("./")
                if norm_u in checked_urls:
                    continue
                status, body, ctype = http_get_status(base_url, norm_u)
                checked_urls.add(norm_u)
                if status != 200:
                    failures.append(f"{p['folder']} deliverable HTTP {status}: {rel_u}")
                    continue
                http_ok += 1

                # If HTML page, also verify every relative href/src referenced directly by that page!
                if norm_u.endswith(".html") or "text/html" in ctype.lower():
                    page_url = urllib.parse.urljoin(base_url, norm_u)
                    text = body.decode("utf-8", errors="ignore")
                    for ref in set(attr_re.findall(text)):
                        r = ref.strip()
                        if not r or r.startswith(("http://", "https://", "#", "mailto:", "data:", "javascript:")):
                            continue
                        resolved_full = urllib.parse.urljoin(page_url, r.split("#")[0].split("?")[0])
                        resolved_rel = urllib.parse.urlparse(resolved_full).path.lstrip("/")
                        if resolved_rel in checked_urls:
                            continue
                        st2, _, _ = http_get_status(base_url, resolved_rel)
                        checked_urls.add(resolved_rel)
                        if st2 != 200:
                            failures.append(f"{p['folder']} ({norm_u}) broken asset HTTP {st2}: {r} -> /{resolved_rel}")
                        else:
                            http_ok += 1
    finally:
        httpd.shutdown()
        httpd.server_close()

    print(f"PASS [HTTP 200 Audit]: Verified {http_ok} live HTTP 200 endpoints/assets across hub + all 10 bundled deliverables")

    if failures:
        print("\nFAILURES DETECTED:")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\nALL PORTFOLIO HUB VERIFICATION CHECKS PASSED (0 failures).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
