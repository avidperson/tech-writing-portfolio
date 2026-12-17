"""Automated verification suite for 06-release-notes-series.

Validates:
1. Archived raw GitHub API JSON and commit log files exist and parse cleanly.
2. Every short SHA (8-char hex) and PR number cited across release notes,
   Source-to-Draft comparison, and HTML showcase matches real archived GitHub data.
3. All 3 standalone release editions include all 4 required headings.
4. Source-to-Draft table contains 5 verified engineering-to-customer mappings.
5. Relative Markdown and HTML links resolve to existing files.
6. HTML showcase meets structural accessibility checks and JS passes syntax check.
7. Zero placeholder tokens or inflated promotional phrasing.
8. README.md Case Study Header has all 5 required subsections and 150-200 words.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw-commits"
RELEASES_DIR = ROOT / "releases"
HTML_DIR = ROOT / "html"

TAGS = ["v2.1.6", "v2.1.7", "v2.2.0"]
REQUIRED_RELEASE_HEADINGS = [
    "## New Features",
    "## Improvements",
    "## Bug Fixes",
    "## Breaking Changes & Migration Notes",
]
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


class StructureChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.h1_count = 0
        self.has_main = False
        self.has_nav = False
        self.has_footer = False
        self.has_caption = False
        self.col_scopes = 0
        self.row_scopes = 0
        self.hrefs: list[str] = []
        self.srcs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        self.tags.append(tag)
        if tag == "h1":
            self.h1_count += 1
        elif tag == "main":
            self.has_main = True
        elif tag == "nav":
            self.has_nav = True
        elif tag == "footer":
            self.has_footer = True
        elif tag == "caption":
            self.has_caption = True
        elif tag == "th":
            if attr_map.get("scope") == "col":
                self.col_scopes += 1
            elif attr_map.get("scope") == "row":
                self.row_scopes += 1
        if "href" in attr_map and attr_map["href"]:
            self.hrefs.append(attr_map["href"])
        if "src" in attr_map and attr_map["src"]:
            self.srcs.append(attr_map["src"])


def check_raw_archives(errors: list[str]) -> tuple[set[str], set[int]]:
    valid_shas: set[str] = set()
    valid_prs: set[int] = set()

    for name in ["fetch-manifest.json", "featured-prs.json"]:
        p = RAW_DIR / name
        if not p.exists():
            errors.append(f"Missing raw archive file: {p.relative_to(ROOT)}")
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        if name == "featured-prs.json":
            for pr in data:
                valid_prs.add(int(pr["number"]))

    for tag in TAGS:
        for suffix in ["-release.json", "-commits.json", "-commits.txt"]:
            p = RAW_DIR / f"{tag}{suffix}"
            if not p.exists():
                errors.append(f"Missing raw archive file: {p.relative_to(ROOT)}")
                continue
            if suffix == "-commits.json":
                cdata = json.loads(p.read_text(encoding="utf-8"))
                for c in cdata.get("commits", []):
                    sha = c.get("short_sha", "")
                    if sha:
                        valid_shas.add(sha.lower())
                    for m in re.findall(r"#(\d{4,6})", c.get("message", "")):
                        valid_prs.add(int(m))
            elif suffix == "-release.json":
                rdata = json.loads(p.read_text(encoding="utf-8"))
                body = rdata.get("body") or ""
                for m in re.findall(r"pull/(\d{4,6})", body):
                    valid_prs.add(int(m))
                for m in re.findall(r"#(\d{4,6})", body):
                    valid_prs.add(int(m))

    return valid_shas, valid_prs


def check_releases(errors: list[str]) -> None:
    for tag in TAGS:
        p = RELEASES_DIR / f"{tag}.md"
        if not p.exists():
            errors.append(f"Missing release edition: {p.relative_to(ROOT)}")
            continue
        text = p.read_text(encoding="utf-8")
        for heading in REQUIRED_RELEASE_HEADINGS:
            if heading not in text:
                errors.append(f"{p.relative_to(ROOT)} missing required heading: {heading}")


def check_source_to_draft(errors: list[str]) -> None:
    p = ROOT / "source-to-draft-comparison.md"
    if not p.exists():
        errors.append("Missing source-to-draft-comparison.md")
        return
    text = p.read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*\*\*\d+\*\*\s*\|", text, flags=re.MULTILINE)
    if len(rows) < 5:
        errors.append(f"source-to-draft-comparison.md has {len(rows)} mapped entries (expected >= 5)")


def check_citations(valid_shas: set[str], valid_prs: set[int], errors: list[str]) -> None:
    docs = [
        RELEASES_DIR / "v2.1.6.md",
        RELEASES_DIR / "v2.1.7.md",
        RELEASES_DIR / "v2.2.0.md",
        RELEASES_DIR / "CHANGELOG.md",
        ROOT / "source-to-draft-comparison.md",
        HTML_DIR / "index.html",
    ]
    for doc in docs:
        if not doc.exists():
            continue
        text = doc.read_text(encoding="utf-8")
        # Check every GitHub PR URL cited
        for pr_str in re.findall(r"github\.com/syncthing/syncthing/pull/(\d+)", text):
            pr_num = int(pr_str)
            if pr_num not in valid_prs:
                errors.append(f"Unverified PR #{pr_num} cited in {doc.relative_to(ROOT)}")
        # Check every 8-char commit SHA cited in code/backticks
        for sha in re.findall(r"(?:commit\s+`|Commit\s+|<code>)([0-9a-f]{8})(?:`|</a>|</code>)", text):
            if sha.lower() not in valid_shas:
                errors.append(f"Unverified commit SHA {sha} cited in {doc.relative_to(ROOT)}")


def check_links_and_editorial(errors: list[str]) -> None:
    md_files = [
        ROOT / "README.md",
        ROOT / "source-to-draft-comparison.md",
        RELEASES_DIR / "CHANGELOG.md",
        RELEASES_DIR / "v2.1.6.md",
        RELEASES_DIR / "v2.1.7.md",
        RELEASES_DIR / "v2.2.0.md",
    ]
    for md in md_files:
        if not md.exists():
            errors.append(f"Missing expected Markdown file: {md.relative_to(ROOT)}")
            continue
        text = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                errors.append(f"Forbidden token matching {pat!r} found in {md.relative_to(ROOT)}")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            resolved = (md.parent / rel).resolve()
            if not resolved.exists():
                errors.append(f"Broken Markdown link {target!r} in {md.relative_to(ROOT)}")


def check_html_and_js(errors: list[str]) -> None:
    html_path = HTML_DIR / "index.html"
    js_path = HTML_DIR / "app.js"
    if not html_path.exists():
        errors.append("Missing html/index.html")
        return

    text = html_path.read_text(encoding="utf-8")
    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            errors.append(f"Forbidden token matching {pat!r} found in html/index.html")

    parser = StructureChecker()
    parser.feed(text)
    if parser.h1_count != 1:
        errors.append(f"html/index.html has {parser.h1_count} <h1> elements (expected 1)")
    if not (parser.has_main and parser.has_nav and parser.has_footer):
        errors.append("html/index.html missing semantic landmark (<main>, <nav>, or <footer>)")
    if not parser.has_caption:
        errors.append("html/index.html table missing <caption>")
    if parser.col_scopes < 4 or parser.row_scopes < 5:
        errors.append(
            f"html/index.html table scopes incomplete (col={parser.col_scopes}, row={parser.row_scopes})"
        )

    for link in parser.hrefs + parser.srcs:
        if link.startswith(("http://", "https://", "#", "mailto:")):
            continue
        rel = link.split("#", 1)[0]
        resolved = (html_path.parent / rel).resolve()
        if not resolved.exists():
            errors.append(f"Broken HTML asset/link {link!r} in html/index.html")

    # Verify JS syntax with node --check
    res = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
    if res.returncode != 0:
        errors.append(f"JavaScript syntax check failed for html/app.js: {res.stderr.strip()}")


def check_readme_case_study(errors: list[str]) -> int:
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
    valid_shas, valid_prs = check_raw_archives(errors)
    check_releases(errors)
    check_source_to_draft(errors)
    check_citations(valid_shas, valid_prs, errors)
    check_links_and_editorial(errors)
    check_html_and_js(errors)
    word_count = check_readme_case_study(errors)

    print(f"Verified raw GitHub archive: {len(valid_shas)} commit SHAs, {len(valid_prs)} PR/issue refs across {len(TAGS)} releases")
    print(f"README.md Case Study Header word count: {word_count} words (required: 150-200)")

    if errors:
        print("\nFAILURES DETECTED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nALL RELEASE NOTES, CITATION, HTML/JS, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
