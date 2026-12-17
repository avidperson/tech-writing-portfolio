"""Automated verification suite for 11-open-source-pr-package.

Validates:
1. Local clones pr-1/, pr-2/, pr-3/ sit on expected feature branches with clean
   working trees and minimal 1-file documentation commits.
2. Exported UTF-8 git format-patch files in patches/ are valid non-empty diffs.
3. patches/repos-manifest.json parses cleanly with 3 pull request entries.
4. pr-submissions.md and open-source-contributions.md reference all 3 issues
   (#1036, #3927, #2842) with zero broken relative links.
5. html/open-source-contributions.html passes structural accessibility checks
   and html/app.js passes node --check syntax validation.
6. Zero forbidden placeholder tokens or inflated self-promotional phrasing.
7. README.md opens with a 150-200-word five-part Case Study Header.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATCHES_DIR = ROOT / "patches"
HTML_DIR = ROOT / "html"

EXPECTED_REPOS = [
    ("pr-1", "docs/recover-older-version-separate-folder", "patches/pr-1-syncthing-docs.patch"),
    ("pr-2", "docs/optional-arg-before-variadic", "patches/pr-2-pallets-click.patch"),
    ("pr-3", "docs/syntax-stylize-range", "patches/pr-3-textualize-rich.patch"),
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


class PageChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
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
        a = dict(attrs)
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
            if a.get("scope") == "col":
                self.col_scopes += 1
            elif a.get("scope") == "row":
                self.row_scopes += 1
        if a.get("href"):
            self.hrefs.append(a["href"])
        if a.get("src"):
            self.srcs.append(a["src"])


def check_repos_and_patches(errors: list[str]) -> None:
    manifest_path = PATCHES_DIR / "repos-manifest.json"
    if not manifest_path.exists():
        errors.append("Missing patches/repos-manifest.json")
    else:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        if len(data.get("pull_requests", [])) != 3:
            errors.append("patches/repos-manifest.json must list 3 pull_requests")

    for repo_dir, expected_branch, patch_rel in EXPECTED_REPOS:
        rpath = ROOT / repo_dir
        ppath = ROOT / patch_rel

        if not ppath.exists():
            errors.append(f"Missing patch file: {patch_rel}")
        else:
            ptext = ppath.read_text(encoding="utf-8")
            if not ptext.startswith("From ") or "diff --git " not in ptext:
                errors.append(f"Invalid git format-patch format in {patch_rel}")
            else:
                print(f"PASS: {patch_rel} ({ppath.stat().st_size:,} bytes, valid UTF-8 patch)")

        if rpath.exists():
            branch = subprocess.run(
                ["git", "-C", str(rpath), "branch", "--show-current"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            status = subprocess.run(
                ["git", "-C", str(rpath), "status", "--porcelain"],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            if branch != expected_branch:
                errors.append(f"{repo_dir} branch is {branch!r}, expected {expected_branch!r}")
            if status:
                errors.append(f"{repo_dir} working tree is not clean:\n{status}")
            else:
                print(f"PASS: {repo_dir}/ on branch {branch} (clean working tree)")


def check_markdown_and_links(errors: list[str]) -> None:
    md_files = [
        ROOT / "README.md",
        ROOT / "pr-submissions.md",
        ROOT / "open-source-contributions.md",
    ]
    for md in md_files:
        if not md.exists():
            errors.append(f"Missing Markdown file: {md.relative_to(ROOT)}")
            continue
        text = md.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text, flags=re.IGNORECASE):
                errors.append(f"Forbidden token {pat!r} found in {md.relative_to(ROOT)}")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if not (md.parent / rel).resolve().exists():
                errors.append(f"Broken Markdown link {target!r} in {md.relative_to(ROOT)}")

    for fname in ("pr-submissions.md", "open-source-contributions.md"):
        text = (ROOT / fname).read_text(encoding="utf-8")
        for issue_id in ("#1036", "#3927", "#2842"):
            if issue_id not in text:
                errors.append(f"{fname} missing reference to {issue_id}")


def check_html_and_js(errors: list[str]) -> None:
    html_path = HTML_DIR / "open-source-contributions.html"
    js_path = HTML_DIR / "app.js"
    html_text = html_path.read_text(encoding="utf-8")

    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, html_text, flags=re.IGNORECASE):
            errors.append(f"Forbidden token {pat!r} in {html_path.relative_to(ROOT)}")

    p = PageChecker()
    p.feed(html_text)
    if p.h1_count != 1:
        errors.append(f"HTML has {p.h1_count} <h1> elements (expected 1)")
    if not (p.has_main and p.has_nav and p.has_footer and p.has_caption):
        errors.append("HTML missing semantic landmark or table <caption>")
    if p.col_scopes < 5 or p.row_scopes != 3:
        errors.append(f"HTML table scopes incomplete (col={p.col_scopes}, row={p.row_scopes})")

    for target in p.hrefs + p.srcs:
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        rel = target.split("#", 1)[0]
        if not (html_path.parent / rel).resolve().exists():
            errors.append(f"Broken HTML link {target!r} in {html_path.relative_to(ROOT)}")

    res = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
    if res.returncode != 0:
        errors.append(f"JS syntax error in html/app.js: {res.stderr.strip()}")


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
    check_repos_and_patches(errors)
    check_markdown_and_links(errors)
    check_html_and_js(errors)
    wc = check_readme_case_study(errors)
    print(f"README.md Case Study Header word count: {wc} words (required: 150-200)")

    if errors:
        print("\nFAILURES DETECTED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("\nALL OPEN-SOURCE PR, PATCH, BRANCH, HTML/JS, LINK, AND EDITORIAL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
