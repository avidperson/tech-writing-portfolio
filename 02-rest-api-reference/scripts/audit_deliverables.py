#!/usr/bin/env python3
"""
Local Link, Asset, Case Study Word-Count, and Editorial Integrity Auditor
for 02-rest-api-reference.
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = PROJECT_ROOT / "site"

FORBIDDEN_PHRASES = [
    "lorem ipsum",
    "[insert screenshot]",
    "mastered",
    "industry-leading",
    "world-class",
]


class HtmlLinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        amap = dict(attrs)
        if amap.get("id"):
            self.ids.add(amap["id"])
        if tag in ("a", "link") and amap.get("href"):
            self.refs.append((tag, amap["href"]))
        elif tag in ("script", "img") and amap.get("src"):
            self.refs.append((tag, amap["src"]))


def strip_fenced_code(md_text: str) -> str:
    return re.sub(r"```.*?```", "", md_text, flags=re.S)


def main() -> int:
    errors: list[str] = []

    # 1. Verify required project deliverables exist
    required = [
        "openapi.yaml",
        "redocly.yaml",
        "package.json",
        "quickstart.md",
        "examples/quickstart_forecast.py",
        "examples/verify_quickstart_examples.py",
        "examples/responses/capture-manifest.json",
        "site/index.html",
        "site/styles.css",
        "site/api-reference.html",
        "site/openapi.yaml",
        "README.md",
    ]
    for rel in required:
        p = PROJECT_ROOT / rel
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"Missing or empty deliverable: {rel}")

    # 2. Check HTML internal links & anchors inside site/
    html_pages: dict[Path, HtmlLinkExtractor] = {}
    for html_path in sorted(SITE_DIR.glob("*.html")):
        ext = HtmlLinkExtractor()
        ext.feed(html_path.read_text(encoding="utf-8"))
        html_pages[html_path.resolve()] = ext

    html_links_checked = 0
    for html_path, ext in html_pages.items():
        for tag, raw_ref in ext.refs:
            ref = raw_ref.strip()
            if not ref or ref.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                continue
            html_links_checked += 1
            path_part, frag = urldefrag(ref)
            target = (html_path.parent / unquote(path_part)).resolve() if path_part else html_path
            if not target.is_file():
                errors.append(f"[{html_path.name}] Broken {tag} reference: '{raw_ref}'")
                continue
            if frag and target in html_pages and frag not in html_pages[target].ids:
                errors.append(f"[{html_path.name}] Missing anchor '#{frag}' in {target.name}")

    # 3. Check Markdown files for relative links, placeholders, and README Case Study Header
    md_files = sorted(
        p for p in PROJECT_ROOT.rglob("*.md") if "node_modules" not in p.parts and ".venv" not in p.parts
    )
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    for md_file in md_files:
        rel_md = md_file.relative_to(PROJECT_ROOT).as_posix()
        raw = md_file.read_text(encoding="utf-8")
        lower = raw.lower()
        for bad in FORBIDDEN_PHRASES:
            if bad in lower:
                errors.append(f"[{rel_md}] Forbidden phrase: '{bad}'")
        if re.search(r"\btbd\b", lower):
            errors.append(f"[{rel_md}] Forbidden placeholder 'TBD'")

        for match in md_link_re.findall(strip_fenced_code(raw)):
            target_str = match.strip().split()[0]
            if target_str.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel_part = unquote(target_str.split("#")[0])
            if rel_part and not (md_file.parent / rel_part).resolve().exists():
                errors.append(f"[{rel_md}] Broken Markdown link: '{target_str}'")

    readme = PROJECT_ROOT / "README.md"
    if readme.is_file():
        text = readme.read_text(encoding="utf-8")
        for h in [
            "### Project Goal & Audience",
            "### Scope & Ownership",
            "### Tools & Workflow",
            "### Key Editorial Decisions",
            "### Deliverable Links",
        ]:
            if h not in text:
                errors.append(f"[README.md] Missing Case Study subsection: {h}")
        m = re.search(r"## Case Study\s+(.*?)(?:\n## |\n---|\Z)", text, flags=re.S)
        if not m:
            errors.append("[README.md] Missing '## Case Study' section")
        else:
            words = len(re.sub(r"^###\s+", "", m.group(1), flags=re.M).split())
            if not (150 <= words <= 200):
                errors.append(f"[README.md] Case Study word count {words} outside 150-200")
            else:
                print(f"README.md Case Study Header word count: {words} words (150-200) -> PASS")

    print(f"Static HTML pages checked: {len(html_pages)} ({html_links_checked} local refs)")
    print(f"Markdown files checked:    {len(md_files)}")

    if errors:
        print("\nAUDIT FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nALL DELIVERABLE, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
