"""Data models and report serializers for doccheck scan results."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Finding:
    """Single validation diagnostic produced during a documentation scan."""

    file: str
    line: int
    rule: str
    message: str
    severity: str = "error"

    def format_line(self) -> str:
        return f"{self.file}:{self.line}: [{self.rule}] {self.message}"


@dataclass
class ScanReport:
    """Aggregated statistics and ordered findings from a doccheck scan run."""

    root: str
    files_scanned: int = 0
    markdown_files: int = 0
    xml_files: int = 0
    internal_links_checked: int = 0
    external_links_checked: int = 0
    headings_checked: int = 0
    findings: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return len(self.findings) == 0

    def sorted_findings(self) -> list[Finding]:
        return sorted(self.findings, key=lambda f: (f.file, f.line, f.rule, f.message))

    def to_dict(self) -> dict[str, Any]:
        ordered = self.sorted_findings()
        return {
            "root": self.root,
            "status": "PASS" if self.passed else "FAIL",
            "summary": {
                "files_scanned": self.files_scanned,
                "markdown_files": self.markdown_files,
                "xml_files": self.xml_files,
                "internal_links_checked": self.internal_links_checked,
                "external_links_checked": self.external_links_checked,
                "headings_checked": self.headings_checked,
                "issues_found": len(ordered),
            },
            "findings": [asdict(item) for item in ordered],
        }

    def format_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False) + "\n"

    def format_text(self) -> str:
        ordered = self.sorted_findings()
        lines: list[str] = [
            f"doccheck scan target: {self.root}",
            (
                f"Scanned {self.files_scanned} file(s) "
                f"({self.markdown_files} Markdown, {self.xml_files} XML/DITA) | "
                f"Headings: {self.headings_checked} | "
                f"Internal links: {self.internal_links_checked} | "
                f"External links: {self.external_links_checked}"
            ),
        ]
        if not ordered:
            lines.append("Result: PASS (0 issues found)")
        else:
            lines.append(f"Result: FAIL ({len(ordered)} issue(s) found)")
            lines.append("")
            for item in ordered:
                lines.append(f"  {item.format_line()}")
        return "\n".join(lines) + "\n"
