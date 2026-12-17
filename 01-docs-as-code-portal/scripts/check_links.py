#!/usr/bin/env python3
"""
Local Link, Anchor, SVG & Editorial Integrity Validator for 01-docs-as-code-portal.

Validates:
1. Compiled MkDocs HTML output in site/ (all internal links, assets, and #anchor fragments).
2. Original SVG diagrams (XML well-formedness, <title>, and <desc> accessibility metadata).
3. Source Markdown files (relative links outside fenced code blocks, zero placeholder/fluff strings).
4. README.md 5-part Case Study Header structure and 150-200 word-count constraint (when present).
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin

PORTAL_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = PORTAL_ROOT / "site"
DOCS_DIR = PORTAL_ROOT / "docs"

EXPECTED_SITE_PAGES = [
    "index.html",
    "tutorials/quickstart/index.html",
    "how-to/ignore-patterns/index.html",
    "how-to/file-versioning/index.html",
    "how-to/folder-types/index.html",
    "how-to/remote-gui-ssh/index.html",
    "reference/configuration/index.html",
    "reference/cli/index.html",
    "reference/troubleshooting/index.html",
]

EXPECTED_SVGS = [
    "assets/images/syncthing-architecture.svg",
    "assets/images/syncthing-sync-flow.svg",
]

FORBIDDEN_PHRASES = [
    "lorem ipsum",
    "[insert screenshot]",
    "mastered",
    "industry-leading",
    "world-class",
]


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if attr_map.get("id"):
            self.ids.add(attr_map["id"])
        if tag == "a" and attr_map.get("name"):
            self.ids.add(attr_map["name"])

        if tag in ("a", "link") and attr_map.get("href"):
            self.refs.append((tag, attr_map["href"]))
        elif tag in ("img", "script") and attr_map.get("src"):
            self.refs.append((tag, attr_map["src"]))


def strip_fenced_code(md_text: str) -> str:
    return re.sub(r"```.*?```", "", md_text, flags=re.S)


def check_svgs(errors: list[str]) -> int:
    checked = 0
    svg_ns = "{http://www.w3.org/2000/svg}"
    for rel in EXPECTED_SVGS:
        for base_label, base_dir in (("docs", DOCS_DIR), ("site", SITE_DIR)):
            svg_path = base_dir / rel
            if not svg_path.is_file():
                errors.append(f"Missing SVG in {base_label}: {rel}")
                continue
            try:
                tree = ET.parse(svg_path)
                root = tree.getroot()
                title = root.find(f"{svg_ns}title")
                desc = root.find(f"{svg_ns}desc")
                if title is None or not (title.text or "").strip():
                    errors.append(f"SVG missing non-empty <title>: {svg_path}")
                if desc is None or not (desc.text or "").strip():
                    errors.append(f"SVG missing non-empty <desc>: {svg_path}")
                checked += 1
            except ET.ParseError as exc:
                errors.append(f"Invalid SVG XML in {svg_path}: {exc}")
    return checked


def check_built_site(errors: list[str]) -> tuple[int, int]:
    if not SITE_DIR.is_dir():
        errors.append(f"Compiled site directory missing: {SITE_DIR}")
        return 0, 0

    for expected in EXPECTED_SITE_PAGES:
        if not (SITE_DIR / expected).is_file():
            errors.append(f"Expected compiled page missing: site/{expected}")

    html_files = sorted(SITE_DIR.rglob("*.html"))
    parsed_pages: dict[Path, PageInspector] = {}

    for html_file in html_files:
        inspector = PageInspector()
        inspector.feed(html_file.read_text(encoding="utf-8"))
        parsed_pages[html_file.resolve()] = inspector

    links_checked = 0
    for html_file, inspector in parsed_pages.items():
        rel_source = html_file.relative_to(SITE_DIR).as_posix()
        base_virtual_url = "https://local.test/" + rel_source

        for tag, raw_ref in inspector.refs:
            ref = raw_ref.strip()
            if not ref or ref.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "data:")):
                continue

            links_checked += 1
            joined = urljoin(base_virtual_url, ref)
            clean_url, fragment = urldefrag(joined)

            if not clean_url.startswith("https://local.test/"):
                errors.append(f"[{rel_source}] Link escaped site root: {raw_ref}")
                continue

            rel_target = unquote(clean_url[len("https://local.test/") :])
            target_path = (SITE_DIR / rel_target).resolve()

            if target_path.is_dir():
                target_path = (target_path / "index.html").resolve()
            elif not target_path.exists() and not target_path.suffix:
                candidate = (target_path / "index.html").resolve()
                if candidate.exists():
                    target_path = candidate

            if not target_path.is_file():
                errors.append(f"[{rel_source}] Broken {tag} reference '{raw_ref}' -> '{rel_target}'")
                continue

            if fragment and target_path.suffix == ".html":
                decoded_frag = unquote(fragment)
                target_inspector = parsed_pages.get(target_path)
                if target_inspector and decoded_frag not in target_inspector.ids:
                    errors.append(
                        f"[{rel_source}] Missing anchor '#{decoded_frag}' in "
                        f"'{target_path.relative_to(SITE_DIR).as_posix()}' (from '{raw_ref}')"
                    )

    return len(html_files), links_checked


def check_markdown_sources(errors: list[str]) -> int:
    md_files = sorted(
        p
        for p in PORTAL_ROOT.rglob("*.md")
        if ".venv" not in p.parts and "site" not in p.parts
    )
    md_link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

    for md_file in md_files:
        rel_md = md_file.relative_to(PORTAL_ROOT).as_posix()
        raw_text = md_file.read_text(encoding="utf-8")
        stripped = strip_fenced_code(raw_text)

        lower_raw = raw_text.lower()
        for phrase in FORBIDDEN_PHRASES:
            if phrase in lower_raw:
                errors.append(f"[{rel_md}] Forbidden phrase detected: '{phrase}'")
        if re.search(r"\btbd\b", lower_raw):
            errors.append(f"[{rel_md}] Forbidden placeholder 'TBD' detected")

        for match in md_link_re.findall(stripped):
            target = match.strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = unquote(target.split("#")[0])
            if not path_part:
                continue
            resolved = (md_file.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"[{rel_md}] Broken Markdown relative link: '{target}'")

    readme_path = PORTAL_ROOT / "README.md"
    if readme_path.is_file():
        readme_text = readme_path.read_text(encoding="utf-8")
        required_headings = [
            "### Project Goal & Audience",
            "### Scope & Ownership",
            "### Tools & Workflow",
            "### Key Editorial Decisions",
            "### Deliverable Links",
        ]
        for heading in required_headings:
            if heading not in readme_text:
                errors.append(f"[README.md] Missing Case Study subsection: {heading}")

        m = re.search(r"## Case Study\s+(.*?)(?:\n## |\Z)", readme_text, flags=re.S)
        if not m:
            errors.append("[README.md] Missing '## Case Study' section")
        else:
            cs_words = len(re.sub(r"^###\s+", "", m.group(1), flags=re.M).split())
            if not (150 <= cs_words <= 200):
                errors.append(
                    f"[README.md] Case Study word count is {cs_words} words (must be 150-200 words)"
                )
            else:
                print(f"README.md Case Study Header word count: {cs_words} words (150-200) -> PASS")

    return len(md_files)


def main() -> int:
    errors: list[str] = []

    doc_pages = sorted(DOCS_DIR.rglob("*.md"))
    if len(doc_pages) != 9:
        errors.append(f"Expected 9 authored Markdown pages in docs/, found {len(doc_pages)}")

    html_count, links_count = check_built_site(errors)
    svg_checks = check_svgs(errors)
    md_count = check_markdown_sources(errors)

    print(f"Authored docs/ pages verified: {len(doc_pages)}")
    print(f"Compiled HTML pages scanned:   {html_count}")
    print(f"Internal links/anchors tested: {links_count}")
    print(f"SVG XML & a11y checks passed:  {svg_checks}")
    print(f"Markdown files audited:        {md_count}")

    if errors:
        print("\nVALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("\nALL LINK, ANCHOR, SVG, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
