"""Unit and integration tests for Markdown/XML link scanning and external HTTP checks."""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from doccheck.scanner import scan_paths

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class _StubHTTPHandler(BaseHTTPRequestHandler):
    def do_HEAD(self) -> None:  # noqa: N802
        if self.path == "/ok":
            self.send_response(200)
        elif self.path == "/head-blocked":
            # Force fallback to GET
            self.send_response(405)
        else:
            self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/ok", "/head-blocked"):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not Found")

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        return


@pytest.fixture()
def local_http_server() -> str:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _StubHTTPHandler)
    host, port = server.server_address
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()


def test_clean_samples_pass_with_zero_findings() -> None:
    report = scan_paths(PROJECT_ROOT / "samples" / "clean-docs")
    assert report.passed
    assert report.files_scanned == 3
    assert report.markdown_files == 2
    assert report.xml_files == 1
    assert report.internal_links_checked == 8


def test_defective_samples_report_exact_expected_rules() -> None:
    report = scan_paths(PROJECT_ROOT / "samples" / "defective-docs")
    assert not report.passed
    rules = {(f.file, f.rule) for f in report.findings}
    assert rules == {
        ("broken-guide.md", "HEADING_SKIP"),
        ("broken-guide.md", "MULTIPLE_H1"),
        ("broken-guide.md", "BROKEN_INTERNAL_LINK"),
        ("broken-guide.md", "BROKEN_ANCHOR"),
        ("broken-topic.dita", "EMPTY_XML_TITLE"),
        ("broken-topic.dita", "BROKEN_INTERNAL_LINK"),
        ("broken-topic.dita", "BROKEN_ANCHOR"),
    }


def test_inline_code_and_fenced_blocks_do_not_trigger_false_broken_links(tmp_path: Path) -> None:
    doc = tmp_path / "doc.md"
    doc.write_text(
        "# Clean Doc\n\n"
        "Inline code `[example](nonexistent.md)` is not a real link.\n\n"
        "```markdown\n"
        "[Template Link](../missing/<placeholder>.md)\n"
        "```\n",
        encoding="utf-8",
    )
    report = scan_paths(tmp_path)
    assert report.passed
    assert report.internal_links_checked == 0


def test_malformed_xml_reports_rule_without_crashing(tmp_path: Path) -> None:
    bad_xml = tmp_path / "corrupt.dita"
    bad_xml.write_text("<topic id='x'><title>Unclosed", encoding="utf-8")
    report = scan_paths(tmp_path)
    assert not report.passed
    assert len(report.findings) == 1
    assert report.findings[0].rule == "MALFORMED_XML"


def test_external_link_check_handles_200_405_fallback_and_404(
    tmp_path: Path, local_http_server: str
) -> None:
    md = tmp_path / "links.md"
    md.write_text(
        "# External Check\n\n"
        f"- [Healthy]({local_http_server}/ok)\n"
        f"- [HEAD 405 Fallback]({local_http_server}/head-blocked)\n"
        f"- [Dead Link]({local_http_server}/missing-page)\n",
        encoding="utf-8",
    )

    offline_report = scan_paths(tmp_path, check_external=False)
    assert offline_report.passed
    assert offline_report.external_links_checked == 0

    online_report = scan_paths(tmp_path, check_external=True, timeout=5.0)
    assert online_report.external_links_checked == 3
    assert len(online_report.findings) == 1
    assert online_report.findings[0].rule == "BROKEN_EXTERNAL_LINK"
    assert "/missing-page" in online_report.findings[0].message
