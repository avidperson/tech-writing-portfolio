"""Fetch real release metadata, commit logs, and PR details for 3 consecutive
Syncthing releases (v2.1.6, v2.1.7, v2.2.0) from the public GitHub REST API
and archive the raw JSON + readable commit logs under raw-commits/.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "raw-commits"
REPO = "syncthing/syncthing"

RELEASES = [
    ("v2.1.5", "v2.1.6"),
    ("v2.1.6", "v2.1.7"),
    ("v2.1.7", "v2.2.0"),
]

# Key PRs featured in the Source-to-Draft editorial comparison table
FEATURED_PRS = [10810, 10930, 10929, 10918, 10889, 10838, 10944, 10916, 10880, 10874]


def github_get(path: str) -> dict | list:
    url = f"https://api.github.com/{path.lstrip('/')}"
    headers = {
        "User-Agent": "tech-writing-portfolio-release-notes",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"ERROR: HTTP {exc.code} for {url}: {body[:300]}", file=sys.stderr)
        raise


def write_json(path: Path, data: object) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    summary: dict[str, object] = {"repository": REPO, "releases": []}

    for base_tag, head_tag in RELEASES:
        print(f"Fetching release {head_tag} and compare {base_tag}...{head_tag}...")
        rel = github_get(f"repos/{REPO}/releases/tags/{head_tag}")
        cmp_data = github_get(f"repos/{REPO}/compare/{base_tag}...{head_tag}")

        # Save full raw release payload
        write_json(RAW_DIR / f"{head_tag}-release.json", rel)

        # Save structured raw commit log (trimmed of giant patch diffs to keep repo clean)
        commits_clean = []
        log_lines = [
            f"# Raw GitHub Commit Log: {REPO} ({base_tag}...{head_tag})",
            f"# Release Published: {rel.get('published_at')}",
            f"# Release URL: {rel.get('html_url')}",
            f"# Total Commits: {cmp_data.get('total_commits')}",
            "",
        ]
        for c in cmp_data.get("commits", []):
            commit_obj = c.get("commit", {})
            author_obj = commit_obj.get("author", {})
            msg = commit_obj.get("message", "")
            subject = msg.splitlines()[0] if msg else ""
            entry = {
                "sha": c.get("sha"),
                "short_sha": (c.get("sha") or "")[:8],
                "date": author_obj.get("date"),
                "author_name": author_obj.get("name"),
                "author_login": (c.get("author") or {}).get("login"),
                "subject": subject,
                "message": msg,
                "html_url": c.get("html_url"),
            }
            commits_clean.append(entry)
            log_lines.append(
                f"{entry['short_sha']} | {entry['date'][:10]} | "
                f"{entry['author_login'] or entry['author_name']} | {subject}"
            )

        write_json(
            RAW_DIR / f"{head_tag}-commits.json",
            {
                "base_tag": base_tag,
                "head_tag": head_tag,
                "compare_url": cmp_data.get("html_url"),
                "total_commits": cmp_data.get("total_commits"),
                "commits": commits_clean,
            },
        )
        (RAW_DIR / f"{head_tag}-commits.txt").write_text(
            "\n".join(log_lines) + "\n", encoding="utf-8"
        )

        summary["releases"].append(
            {
                "tag": head_tag,
                "previous_tag": base_tag,
                "published_at": rel.get("published_at"),
                "html_url": rel.get("html_url"),
                "compare_url": cmp_data.get("html_url"),
                "total_commits": cmp_data.get("total_commits"),
            }
        )

    # Fetch detailed PR metadata for technical accuracy verification
    prs_archive = []
    print(f"Fetching {len(FEATURED_PRS)} PR details for technical verification...")
    for pr_num in FEATURED_PRS:
        pr = github_get(f"repos/{REPO}/pulls/{pr_num}")
        prs_archive.append(
            {
                "number": pr.get("number"),
                "title": pr.get("title"),
                "html_url": pr.get("html_url"),
                "state": pr.get("state"),
                "merged_at": pr.get("merged_at"),
                "merge_commit_sha": pr.get("merge_commit_sha"),
                "user_login": (pr.get("user") or {}).get("login"),
                "labels": [lbl.get("name") for lbl in pr.get("labels", [])],
                "changed_files": pr.get("changed_files"),
                "additions": pr.get("additions"),
                "deletions": pr.get("deletions"),
                "body": pr.get("body") or "",
            }
        )
    write_json(RAW_DIR / "featured-prs.json", prs_archive)
    write_json(RAW_DIR / "fetch-manifest.json", summary)

    print("PASS: Archived all 3 releases, commit logs, and PR metadata in raw-commits/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
