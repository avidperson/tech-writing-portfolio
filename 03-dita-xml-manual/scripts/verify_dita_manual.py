"""Automated verification suite for 03-dita-xml-manual.

Validates:
1. All 12 DITA 1.3 XML source files (manual.ditamap, keys.ditamap,
   reuse/warnings-warehouse.dita, 3 Concepts, 4 Tasks, 2 References) exist,
   declare official OASIS DITA DTDs, and parse cleanly as XML.
2. Source reuse mechanics: >= 4 conref usages, >= 10 keyref usages, and a
   <reltable> inside manual.ditamap.
3. Single-sourced HTML5 output (out/html5/) contains index.html, manual.css,
   and all 9 compiled topic pages with resolved keyrefs/conrefs and 0 broken
   relative links.
4. Single-sourced PDF output (out/pdf/manual.pdf) exists, has valid %PDF-
   header, contains native PDF outline bookmarks (/Outlines), and non-zero pages.
5. Zero forbidden placeholder tokens or promotional phrasing; README.md opens
   with a 150-200-word five-part Case Study Header.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_HTML5 = ROOT / "out" / "html5"
OUT_PDF = ROOT / "out" / "pdf" / "manual.pdf"

CONCEPTS = [
    "topics/concepts/c-headless-architecture.dita",
    "topics/concepts/c-ssh-key-authentication.dita",
    "topics/concepts/c-storage-and-power.dita",
]
TASKS = [
    "topics/tasks/t-flash-os-lite.dita",
    "topics/tasks/t-first-boot-ssh.dita",
    "topics/tasks/t-harden-ssh-firewall.dita",
    "topics/tasks/t-configure-auto-updates.dita",
]
REFERENCES = [
    "topics/reference/r-admin-commands.dita",
    "topics/reference/r-ports-and-paths.dita",
]
ALL_TOPICS = CONCEPTS + TASKS + REFERENCES
ALL_XML = ["manual.ditamap", "keys.ditamap", "reuse/warnings-warehouse.dita", *ALL_TOPICS]

REQUIRED_CASE_STUDY_SUBSECTIONS = [
    "### Project Goal & Audience",
    "### Scope & Ownership",
    "### Tools & Workflow",
    "### Key Editorial Decisions",
    "### Deliverable Links",
]
FORBIDDEN_PATTERNS = [
    r"\bTBD\b",
    r"Lorem ipsum",
    r"\[Insert Screenshot\]",
    r"\bmastered\b",
    r"\bindustry-leading\b",
    r"\bworld-class\b",
]


class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("href"):
            self.refs.append(a["href"])
        if a.get("src"):
            self.refs.append(a["src"])


def check_dita_sources(errors: list[str]) -> None:
    conref_count = 0
    keyref_count = 0
    for rel in ALL_XML:
        p = ROOT / rel
        if not p.exists():
            errors.append(f"Missing DITA XML file: {rel}")
            continue
        raw = p.read_text(encoding="utf-8")
        if "-//OASIS//DTD DITA" not in raw:
            errors.append(f"{rel} missing OASIS DITA DOCTYPE declaration")
        try:
            ET.fromstring(raw)
        except ET.ParseError as exc:
            errors.append(f"XML parse error in {rel}: {exc}")
        conref_count += len(re.findall(r'\bconref="[^"]+"', raw))
        keyref_count += len(re.findall(r'\bkeyref="[^"]+"', raw))

    map_text = (ROOT / "manual.ditamap").read_text(encoding="utf-8")
    if "<reltable" not in map_text:
        errors.append("manual.ditamap missing <reltable>")
    if conref_count < 4:
        errors.append(f"Expected >= 4 conref usages across topics, found {conref_count}")
    if keyref_count < 10:
        errors.append(f"Expected >= 10 keyref usages across topics, found {keyref_count}")
    print(f"PASS: 12 DITA XML files verified ({len(CONCEPTS)} Concept, {len(TASKS)} Task, {len(REFERENCES)} Reference, {conref_count} conrefs, {keyref_count} keyrefs)")


def check_html5_output(errors: list[str]) -> None:
    expected_pages = ["index.html", "manual.css"] + [t.replace(".dita", ".html") for t in ALL_TOPICS]
    for rel in expected_pages:
        p = OUT_HTML5 / rel
        if not p.exists():
            errors.append(f"Missing compiled HTML5 artifact: out/html5/{rel}")

    # Verify keyref and conref resolution inside compiled HTML5 pages
    harden_html = (OUT_HTML5 / "topics/tasks/t-harden-ssh-firewall.html").read_text(encoding="utf-8")
    for expected_snippet in [
        "Raspberry Pi 4 / 5",
        "Ed25519",
        "Always run",
        "sudo ufw allow OpenSSH",
        "Verify key-based SSH login in a second terminal session",
    ]:
        if expected_snippet not in harden_html:
            errors.append(f"Resolved keyref/conref snippet missing in HTML5 output: {expected_snippet!r}")

    # Check all relative links across every compiled HTML5 page
    broken = 0
    for html_file in OUT_HTML5.rglob("*.html"):
        parser = LinkCollector()
        parser.feed(html_file.read_text(encoding="utf-8"))
        for target in parser.refs:
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel_part = target.split("#", 1)[0]
            if not rel_part:
                continue
            if not (html_file.parent / rel_part).resolve().exists():
                errors.append(f"Broken HTML5 link {target!r} in {html_file.relative_to(ROOT)}")
                broken += 1
    if broken == 0:
        print(f"PASS: out/html5/ verified ({len(ALL_TOPICS) + 1} HTML pages, 0 broken relative links, conref/keyref resolved)")


def check_pdf_output(errors: list[str]) -> None:
    if not OUT_PDF.exists():
        errors.append("Missing compiled PDF: out/pdf/manual.pdf")
        return
    data = OUT_PDF.read_bytes()
    if not data.startswith(b"%PDF-"):
        errors.append("out/pdf/manual.pdf does not start with %PDF-")
        return
    pages = len(re.findall(rb"/Type\s*/Page\b", data))
    has_outlines = b"/Outlines" in data
    outline_titles = len(re.findall(rb"/Title\s*\(", data))
    if pages < 5:
        errors.append(f"out/pdf/manual.pdf has unexpectedly few pages ({pages})")
    if not has_outlines or outline_titles < 9:
        errors.append(f"out/pdf/manual.pdf missing PDF outline bookmarks (has_outlines={has_outlines}, titles={outline_titles})")
    else:
        print(f"PASS: out/pdf/manual.pdf verified ({len(data):,} bytes, {pages} pages, {outline_titles} PDF bookmark entries)")


def check_docs_and_case_study(errors: list[str]) -> int:
    for md in [ROOT / "README.md"]:
        text = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                errors.append(f"Forbidden token {pat!r} found in {md.name}")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if not (md.parent / rel).resolve().exists():
                errors.append(f"Broken Markdown link {target!r} in {md.name}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    m = re.search(r"## Case Study\s*(.*?)(?:\n---|\n## |\Z)", readme, flags=re.DOTALL)
    if not m:
        errors.append("README.md missing '## Case Study' section")
        return 0
    block = m.group(1)
    for sub in REQUIRED_CASE_STUDY_SUBSECTIONS:
        if sub not in block:
            errors.append(f"README.md Case Study missing subsection: {sub}")
    plain = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", block)
    plain = re.sub(r"[#`*·|]", " ", plain)
    words = [w for w in plain.split() if re.search(r"[A-Za-z0-9]", w)]
    count = len(words)
    if not (150 <= count <= 200):
        errors.append(f"README.md Case Study word count is {count} (must be 150-200)")
    return count


def main() -> int:
    errors: list[str] = []
    check_dita_sources(errors)
    check_html5_output(errors)
    check_pdf_output(errors)
    wc = check_docs_and_case_study(errors)
    print(f"README.md Case Study Header word count: {wc} words (required: 150-200)")

    if errors:
        print("\nFAILURES DETECTED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nALL DITA XML, REUSE, HTML5, BOOKMARKED PDF, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
