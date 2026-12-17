"""Heading hierarchy validation and anchor slug extraction for Markdown and XML/DITA."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import Iterable

from .models import Finding

FENCE_OPEN_RE = re.compile(r"^\s*(`{3,}|~{3,})")
ATX_HEADING_RE = re.compile(r"^(?:\s{0,3})(#{1,6})(?:[ \t]+(.*?))?[ \t]*#*[ \t]*$")
SETEXT_UNDERLINE_RE = re.compile(r"^(?:\s{0,3})(=+|-+)[ \t]*$")
HTML_ID_RE = re.compile(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)

TOPIC_LIKE_TAGS = {"topic", "concept", "task", "reference", "glossentry", "troubleshooting"}
TITLED_CONTAINER_TAGS = TOPIC_LIKE_TAGS | {"section", "example", "table", "fig"}


@dataclass(frozen=True)
class HeadingEntry:
    line: int
    level: int
    raw_text: str
    slug: str


def strip_inline_markdown(text: str) -> str:
    """Strip inline Markdown links, code ticks, HTML tags, and emphasis markers for slugging."""
    cleaned = re.sub(r"!<[^>]+>", "", text)
    cleaned = re.sub(r"<[^>]+>", "", cleaned)
    cleaned = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", cleaned)
    cleaned = cleaned.replace("`", "")
    cleaned = re.sub(r"[*_~]", "", cleaned)
    return cleaned.strip()


def slugify_heading(text: str) -> str:
    """Generate a GitHub / MkDocs compatible heading anchor slug."""
    plain = strip_inline_markdown(text).lower()
    # Keep word chars (unicode letters/digits/underscore), whitespace, and hyphens
    plain = re.sub(r"[^\w\s-]", "", plain, flags=re.UNICODE)
    plain = re.sub(r"[\s]+", "-", plain.strip())
    plain = re.sub(r"-{2,}", "-", plain)
    return plain.strip("-")


def iter_non_fenced_lines(md_text: str) -> Iterable[tuple[int, str]]:
    """Yield (1-based line_number, raw_line) for lines outside fenced code blocks."""
    in_fence = False
    fence_char = ""
    fence_len = 0

    for idx, line in enumerate(md_text.splitlines(), start=1):
        m = FENCE_OPEN_RE.match(line)
        if m:
            token = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = token[0]
                fence_len = len(token)
                continue
            # Closing fence must use same character, at least fence_len, and only trailing spaces
            close_re = re.compile(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}[ \t]*$")
            if token[0] == fence_char and close_re.match(line):
                in_fence = False
                fence_char = ""
                fence_len = 0
                continue

        if not in_fence:
            yield idx, line


def extract_markdown_headings_and_anchors(md_text: str) -> tuple[list[HeadingEntry], set[str]]:
    """Extract all Markdown headings outside code fences and return (headings, all_anchor_ids)."""
    non_fenced = list(iter_non_fenced_lines(md_text))
    headings: list[HeadingEntry] = []
    anchors: set[str] = set()
    slug_counts: dict[str, int] = {}

    def register_slug(base_slug: str) -> str:
        if not base_slug:
            return ""
        count = slug_counts.get(base_slug, 0)
        slug_counts[base_slug] = count + 1
        final_slug = base_slug if count == 0 else f"{base_slug}-{count}"
        anchors.add(final_slug)
        return final_slug

    i = 0
    while i < len(non_fenced):
        lineno, line = non_fenced[i]

        for html_id in HTML_ID_RE.findall(line):
            anchors.add(html_id)

        # Ignore MkDocs tabbed block markers (`=== "Tab"`) and admonition headers (`!!! note`)
        atx_match = ATX_HEADING_RE.match(line)
        if atx_match:
            hashes, title_part = atx_match.group(1), (atx_match.group(2) or "").strip()
            # Handle optional `{#custom-id}` attr_list syntax
            custom_id_match = re.search(r"\{#([A-Za-z0-9_:-]+)\}\s*$", title_part)
            if custom_id_match:
                custom_slug = custom_id_match.group(1)
                title_part = title_part[: custom_id_match.start()].strip()
                anchors.add(custom_slug)
                slug = custom_slug
            else:
                slug = register_slug(slugify_heading(title_part))
            headings.append(HeadingEntry(line=lineno, level=len(hashes), raw_text=title_part, slug=slug))
            i += 1
            continue

        # Check Setext heading (non-empty text line followed immediately by === or --- on next line)
        if (
            i + 1 < len(non_fenced)
            and non_fenced[i + 1][0] == lineno + 1
            and line.strip()
            and not line.lstrip().startswith((">", "-", "*", "+", "|", "!"))
        ):
            underline_match = SETEXT_UNDERLINE_RE.match(non_fenced[i + 1][1])
            # Avoid treating YAML frontmatter `---` at line 1 as Setext underline
            if underline_match and not (lineno == 1 and line.strip() == "---"):
                level = 1 if underline_match.group(1)[0] == "=" else 2
                raw_title = line.strip()
                slug = register_slug(slugify_heading(raw_title))
                headings.append(HeadingEntry(line=lineno, level=level, raw_text=raw_title, slug=slug))
                i += 2
                continue

        i += 1

    return headings, anchors


def validate_markdown_headings(
    headings: list[HeadingEntry],
    rel_file: str,
    *,
    allow_multiple_h1: bool = False,
) -> list[Finding]:
    """Validate Markdown heading hierarchy rules for a single file."""
    findings: list[Finding] = []
    if not headings:
        return findings

    first = headings[0]
    if first.level > 1:
        findings.append(
            Finding(
                file=rel_file,
                line=first.line,
                rule="MISSING_H1",
                message=f"Document opens at H{first.level} ('{first.raw_text}') instead of H1.",
            )
        )

    h1_count = 0
    prev_level: int | None = None

    for entry in headings:
        if not strip_inline_markdown(entry.raw_text):
            findings.append(
                Finding(
                    file=rel_file,
                    line=entry.line,
                    rule="EMPTY_HEADING",
                    message=f"Heading H{entry.level} contains no visible title text.",
                )
            )

        if entry.level == 1:
            h1_count += 1
            if h1_count > 1 and not allow_multiple_h1:
                findings.append(
                    Finding(
                        file=rel_file,
                        line=entry.line,
                        rule="MULTIPLE_H1",
                        message=f"Multiple H1 headings in one document ('{entry.raw_text}').",
                    )
                )

        if prev_level is not None and entry.level > prev_level + 1:
            findings.append(
                Finding(
                    file=rel_file,
                    line=entry.line,
                    rule="HEADING_SKIP",
                    message=(
                        f"Heading level jumped from H{prev_level} to H{entry.level} "
                        f"('{entry.raw_text}'); expected H{prev_level + 1} or shallower."
                    ),
                )
            )
        prev_level = entry.level

    return findings


def local_tag_name(tag: str) -> str:
    """Strip XML namespace prefix `{ns}local` -> `local`."""
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def element_has_text_or_reuse(elem: ET.Element) -> bool:
    """Return True if an XML <title> has visible text or a DITA conref/conkeyref/keyref attribute."""
    if elem.attrib.get("conref") or elem.attrib.get("conkeyref") or elem.attrib.get("keyref"):
        return True
    full_text = "".join(elem.itertext()).strip()
    return bool(full_text)


def validate_xml_headings(
    root: ET.Element,
    line_map: dict[ET.Element, int],
    rel_file: str,
) -> tuple[int, list[Finding]]:
    """Validate XML/DITA topic and section <title> structure."""
    findings: list[Finding] = []
    titles_checked = 0

    for elem in root.iter():
        tag = local_tag_name(elem.tag)
        lineno = line_map.get(elem, 1)

        if tag == "title":
            titles_checked += 1
            if not element_has_text_or_reuse(elem):
                findings.append(
                    Finding(
                        file=rel_file,
                        line=lineno,
                        rule="EMPTY_XML_TITLE",
                        message="<title> element is empty.",
                    )
                )

        if tag in TOPIC_LIKE_TAGS:
            direct_titles = [child for child in elem if local_tag_name(child.tag) == "title"]
            if not direct_titles:
                findings.append(
                    Finding(
                        file=rel_file,
                        line=lineno,
                        rule="MISSING_XML_TITLE",
                        message=f"<{tag}> element is missing a required direct <title> child.",
                    )
                )

    return titles_checked, findings
