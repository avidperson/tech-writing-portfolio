"""Unit tests for Markdown and XML/DITA heading validation and anchor slugging."""

from __future__ import annotations

from doccheck.headings import (
    extract_markdown_headings_and_anchors,
    slugify_heading,
    validate_markdown_headings,
    validate_xml_headings,
)
from doccheck.scanner import _LineTrackingXMLParser


def test_slugify_heading_strips_formatting_and_punctuation() -> None:
    assert slugify_heading("1. Quickstart: Pair & Sync `Two` **Devices**!") == (
        "1-quickstart-pair-sync-two-devices"
    )
    assert slugify_heading("Exclude Files with [`.stignore`](./ignore.md)") == (
        "exclude-files-with-stignore"
    )


def test_extract_markdown_headings_ignores_indented_fences_and_tracks_duplicates() -> None:
    md = (
        "# Main Title\n\n"
        "    ```bash\n"
        "    # Not a heading inside indented fence\n"
        "    ### Also ignored\n"
        "    ```\n\n"
        "## Overview\n"
        "## Overview\n"
        "### Custom Anchor {#custom-sec}\n"
        '<div id="manual-anchor"></div>\n'
    )
    headings, anchors = extract_markdown_headings_and_anchors(md)
    assert [(h.level, h.slug) for h in headings] == [
        (1, "main-title"),
        (2, "overview"),
        (2, "overview-1"),
        (3, "custom-sec"),
    ]
    assert {"main-title", "overview", "overview-1", "custom-sec", "manual-anchor"} <= anchors


def test_validate_markdown_headings_detects_missing_h1_skip_multiple_and_empty() -> None:
    md = (
        "## Starts at H2\n"
        "#### Jumps to H4\n"
        "# First H1 Late\n"
        "# Second H1\n"
        "##    \n"
    )
    headings, _ = extract_markdown_headings_and_anchors(md)
    findings = validate_markdown_headings(headings, "bad.md")
    rules = [f.rule for f in findings]
    assert "MISSING_H1" in rules
    assert "HEADING_SKIP" in rules
    assert "MULTIPLE_H1" in rules
    assert "EMPTY_HEADING" in rules

    findings_relaxed = validate_markdown_headings(headings, "bad.md", allow_multiple_h1=True)
    assert "MULTIPLE_H1" not in [f.rule for f in findings_relaxed]


def test_setext_headings_parsed_correctly() -> None:
    md = "Document Title\n==============\n\nSection Two\n-----------\n"
    headings, anchors = extract_markdown_headings_and_anchors(md)
    assert [(h.level, h.slug) for h in headings] == [
        (1, "document-title"),
        (2, "section-two"),
    ]
    assert validate_markdown_headings(headings, "setext.md") == []
    assert "section-two" in anchors


def test_validate_xml_headings_detects_missing_and_empty_titles() -> None:
    xml_text = (
        '<?xml version="1.0"?>\n'
        '<map>\n'
        '  <topic id="t1"><p>No title element here</p></topic>\n'
        '  <concept id="c1"><title>   </title></concept>\n'
        '  <task id="ok"><title conref="warehouse.dita#w/t"/></task>\n'
        '</map>\n'
    )
    parser = _LineTrackingXMLParser()
    root = parser.parse(xml_text)
    count, findings = validate_xml_headings(root, parser.line_map, "topics.xml")
    assert count == 2
    assert [(f.rule, f.line) for f in findings] == [
        ("MISSING_XML_TITLE", 3),
        ("EMPTY_XML_TITLE", 4),
    ]
