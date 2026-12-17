"""Directory and file scanner for broken internal/external links and heading rules."""

from __future__ import annotations

import fnmatch
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable
from urllib.parse import unquote, urldefrag
from xml.parsers import expat

from .headings import (
    extract_markdown_headings_and_anchors,
    iter_non_fenced_lines,
    local_tag_name,
    validate_markdown_headings,
    validate_xml_headings,
)
from .models import Finding, ScanReport

MARKDOWN_EXTENSIONS = {".md", ".markdown"}
XML_EXTENSIONS = {".xml", ".dita", ".ditamap"}
SUPPORTED_EXTENSIONS = MARKDOWN_EXTENSIONS | XML_EXTENSIONS

DEFAULT_EXCLUDED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "site",
    "dist",
    "build",
    ".cache",
}

INLINE_CODE_RE = re.compile(r"(`+)([^`]*?)\1")
MD_INLINE_LINK_RE = re.compile(
    r"""!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|([^\s()]+(?:\([^\s()]*\)[^\s()]*)?))(?:\s+["'(][^)\n]*["')])?\s*\)"""
)
MD_REF_DEF_RE = re.compile(r"""^\s{0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?""")
HTML_ATTR_LINK_RE = re.compile(
    r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*["']([^"']+)["']""",
    re.IGNORECASE,
)

XML_LINK_ELEMENTS = {"xref", "link", "topicref", "image", "coderef", "lq", "data-about"}
IGNORED_SCHEMES = ("mailto:", "tel:", "javascript:", "data:")


@dataclass(frozen=True)
class LinkOccurrence:
    source_file: Path
    rel_source: str
    line: int
    raw_target: str
    is_xml: bool
    force_external: bool = False


class _LineTrackingXMLParser:
    """Parse an XML file into an ElementTree while recording 1-based start line numbers per Element."""

    def __init__(self) -> None:
        self.line_map: dict[ET.Element, int] = {}

    def parse(self, text: str) -> ET.Element:
        builder = ET.TreeBuilder()
        expat_parser = expat.ParserCreate()
        stack: list[ET.Element] = []

        def start_element(name: str, attrs: dict[str, str]) -> None:
            elem = builder.start(name, attrs)
            self.line_map[elem] = expat_parser.CurrentLineNumber
            stack.append(elem)

        def end_element(name: str) -> None:
            builder.end(name)
            if stack:
                stack.pop()

        def char_data(data: str) -> None:
            builder.data(data)

        expat_parser.StartElementHandler = start_element
        expat_parser.EndElementHandler = end_element
        expat_parser.CharacterDataHandler = char_data
        expat_parser.Parse(text, True)
        return builder.close()


def _is_excluded(path: Path, scan_root: Path, exclude_globs: list[str], use_default_excludes: bool) -> bool:
    try:
        rel_parts = path.relative_to(scan_root).parts
    except ValueError:
        rel_parts = path.parts

    if use_default_excludes:
        for part in rel_parts[:-1] if path.is_file() else rel_parts:
            if part in DEFAULT_EXCLUDED_DIRS:
                return True

    rel_posix = Path(*rel_parts).as_posix() if rel_parts else path.name
    for pattern in exclude_globs:
        if fnmatch.fnmatch(rel_posix, pattern) or fnmatch.fnmatch(path.name, pattern):
            return True
    return False


def discover_files(
    target: Path,
    *,
    exclude_globs: list[str] | None = None,
    use_default_excludes: bool = True,
) -> list[Path]:
    """Collect supported Markdown and XML/DITA files under target."""
    patterns = exclude_globs or []
    if target.is_file():
        return [target.resolve()] if target.suffix.lower() in SUPPORTED_EXTENSIONS else []

    collected: list[Path] = []
    root = target.resolve()
    for candidate in sorted(root.rglob("*")):
        if not candidate.is_file():
            continue
        if candidate.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if _is_excluded(candidate.resolve(), root, patterns, use_default_excludes):
            continue
        collected.append(candidate.resolve())
    return collected


def extract_markdown_links(md_text: str, source_file: Path, rel_source: str) -> list[LinkOccurrence]:
    """Extract links from Markdown lines outside fenced code blocks and inline code spans."""
    links: list[LinkOccurrence] = []

    for lineno, raw_line in iter_non_fenced_lines(md_text):
        scrubbed = INLINE_CODE_RE.sub("", raw_line)

        for match in MD_INLINE_LINK_RE.finditer(scrubbed):
            url = (match.group(1) or match.group(2) or "").strip()
            if url:
                links.append(LinkOccurrence(source_file, rel_source, lineno, url, is_xml=False))

        ref_match = MD_REF_DEF_RE.match(scrubbed)
        if ref_match:
            url = ref_match.group(1).strip()
            if url:
                links.append(LinkOccurrence(source_file, rel_source, lineno, url, is_xml=False))

        for html_match in HTML_ATTR_LINK_RE.finditer(scrubbed):
            url = html_match.group(1).strip()
            if url:
                links.append(LinkOccurrence(source_file, rel_source, lineno, url, is_xml=False))

    return links


def extract_xml_links_and_ids(
    root: ET.Element,
    line_map: dict[ET.Element, int],
    source_file: Path,
    rel_source: str,
) -> tuple[list[LinkOccurrence], set[str]]:
    """Extract DITA/XML cross-reference links and collect all @id values in the document."""
    links: list[LinkOccurrence] = []
    xml_ids: set[str] = set()
    topic_scoped_ids: set[str] = set()

    def walk(elem: ET.Element, current_topic_id: str | None) -> None:
        tag = local_tag_name(elem.tag)
        elem_id = elem.attrib.get("id", "").strip()
        active_topic = current_topic_id

        if elem_id:
            xml_ids.add(elem_id)
            if tag in {"topic", "concept", "task", "reference", "glossentry", "troubleshooting"}:
                active_topic = elem_id
                topic_scoped_ids.add(elem_id)
            elif active_topic:
                topic_scoped_ids.add(f"{active_topic}/{elem_id}")

        lineno = line_map.get(elem, 1)
        scope = elem.attrib.get("scope", "").strip().lower()

        if tag in XML_LINK_ELEMENTS and elem.attrib.get("href"):
            href = elem.attrib["href"].strip()
            if href:
                links.append(
                    LinkOccurrence(
                        source_file=source_file,
                        rel_source=rel_source,
                        line=lineno,
                        raw_target=href,
                        is_xml=True,
                        force_external=(scope == "external"),
                    )
                )

        if elem.attrib.get("conref"):
            conref = elem.attrib["conref"].strip()
            if conref:
                links.append(
                    LinkOccurrence(
                        source_file=source_file,
                        rel_source=rel_source,
                        line=lineno,
                        raw_target=conref,
                        is_xml=True,
                        force_external=False,
                    )
                )

        for child in elem:
            walk(child, active_topic)

    walk(root, None)
    return links, (xml_ids | topic_scoped_ids)


def probe_external_url(url: str, timeout: float = 10.0) -> tuple[bool, str]:
    """Probe an external HTTP/HTTPS URL via HEAD with automatic fallback to GET."""
    headers = {
        "User-Agent": "doccheck/0.1.0 (+https://github.com/tech-writing-portfolio)",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200)
                if 200 <= status < 400:
                    return True, f"HTTP {status}"
                return False, f"HTTP {status}"
        except urllib.error.HTTPError as http_err:
            if method == "HEAD" and http_err.code in (400, 403, 404, 405, 501):
                continue
            return False, f"HTTP {http_err.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as net_err:
            reason = getattr(net_err, "reason", str(net_err))
            return False, f"Network error: {reason}"

    return False, "Unreachable"


def scan_paths(
    target: Path,
    *,
    check_external: bool = False,
    timeout: float = 10.0,
    max_workers: int = 4,
    allow_multiple_h1: bool = False,
    exclude_globs: list[str] | None = None,
    use_default_excludes: bool = True,
) -> ScanReport:
    """Scan a file or directory tree for broken links, anchor mismatches, and heading errors."""
    resolved_target = target.resolve()
    base_dir = resolved_target.parent if resolved_target.is_file() else resolved_target

    report = ScanReport(root=str(target))
    files = discover_files(
        resolved_target,
        exclude_globs=exclude_globs,
        use_default_excludes=use_default_excludes,
    )

    md_anchors_cache: dict[Path, set[str]] = {}
    xml_ids_cache: dict[Path, set[str]] = {}
    malformed_xml_files: set[Path] = set()
    all_links: list[LinkOccurrence] = []

    def get_rel(path: Path) -> str:
        try:
            return path.relative_to(base_dir).as_posix()
        except ValueError:
            return path.name

    def load_md_anchors(md_path: Path) -> set[str]:
        if md_path not in md_anchors_cache:
            text = md_path.read_text(encoding="utf-8", errors="replace")
            _, anchors = extract_markdown_headings_and_anchors(text)
            md_anchors_cache[md_path] = anchors
        return md_anchors_cache[md_path]

    def load_xml_ids(xml_path: Path) -> set[str] | None:
        if xml_path in malformed_xml_files:
            return None
        if xml_path not in xml_ids_cache:
            text = xml_path.read_text(encoding="utf-8", errors="replace")
            parser = _LineTrackingXMLParser()
            try:
                root = parser.parse(text)
            except expat.ExpatError:
                malformed_xml_files.add(xml_path)
                return None
            _, ids = extract_xml_links_and_ids(root, parser.line_map, xml_path, get_rel(xml_path))
            xml_ids_cache[xml_path] = ids
        return xml_ids_cache[xml_path]

    # Phase 1: Parse scanned files, validate headings, and collect link occurrences
    for file_path in files:
        report.files_scanned += 1
        rel_file = get_rel(file_path)
        ext = file_path.suffix.lower()

        if ext in MARKDOWN_EXTENSIONS:
            report.markdown_files += 1
            text = file_path.read_text(encoding="utf-8", errors="replace")
            headings, anchors = extract_markdown_headings_and_anchors(text)
            md_anchors_cache[file_path] = anchors
            report.headings_checked += len(headings)
            report.findings.extend(
                validate_markdown_headings(
                    headings,
                    rel_file,
                    allow_multiple_h1=allow_multiple_h1,
                )
            )
            all_links.extend(extract_markdown_links(text, file_path, rel_file))
        elif ext in XML_EXTENSIONS:
            report.xml_files += 1
            text = file_path.read_text(encoding="utf-8", errors="replace")
            parser = _LineTrackingXMLParser()
            try:
                root = parser.parse(text)
            except expat.ExpatError as exc:
                malformed_xml_files.add(file_path)
                report.findings.append(
                    Finding(
                        file=rel_file,
                        line=getattr(exc, "lineno", 1) or 1,
                        rule="MALFORMED_XML",
                        message=f"XML syntax error: {expat.ErrorString(exc.code)}.",
                    )
                )
                continue

            titles_count, xml_heading_findings = validate_xml_headings(root, parser.line_map, rel_file)
            report.headings_checked += titles_count
            report.findings.extend(xml_heading_findings)

            xml_links, xml_ids = extract_xml_links_and_ids(root, parser.line_map, file_path, rel_file)
            xml_ids_cache[file_path] = xml_ids
            all_links.extend(xml_links)

    # Phase 2: Resolve internal links and collect external links
    external_occurrences: dict[str, list[LinkOccurrence]] = {}

    for occ in all_links:
        raw = occ.raw_target.strip()
        if not raw or raw.lower().startswith(IGNORED_SCHEMES):
            continue

        is_http = raw.lower().startswith(("http://", "https://"))
        if is_http or occ.force_external:
            if is_http and check_external:
                external_occurrences.setdefault(raw, []).append(occ)
            elif occ.force_external and not is_http:
                report.findings.append(
                    Finding(
                        file=occ.rel_source,
                        line=occ.line,
                        rule="BROKEN_EXTERNAL_LINK",
                        message=f"External link '{raw}' is missing an http:// or https:// scheme.",
                    )
                )
            continue

        report.internal_links_checked += 1
        path_part, fragment = urldefrag(raw)
        clean_path = unquote(path_part.split("?", 1)[0])
        decoded_frag = unquote(fragment).lstrip(".") if occ.is_xml and fragment.startswith("./") else unquote(fragment)

        if not clean_path:
            target_path = occ.source_file
        else:
            candidate = (occ.source_file.parent / clean_path).resolve()
            if candidate.is_dir():
                for index_name in ("index.md", "README.md", "index.html"):
                    if (candidate / index_name).is_file():
                        candidate = (candidate / index_name).resolve()
                        break
            target_path = candidate

        if not target_path.exists():
            report.findings.append(
                Finding(
                    file=occ.rel_source,
                    line=occ.line,
                    rule="BROKEN_INTERNAL_LINK",
                    message=f"Target path does not exist: '{raw}'.",
                )
            )
            continue

        if decoded_frag and target_path.is_file():
            target_ext = target_path.suffix.lower()
            if target_ext in MARKDOWN_EXTENSIONS:
                valid_anchors = load_md_anchors(target_path)
                if decoded_frag not in valid_anchors:
                    report.findings.append(
                        Finding(
                            file=occ.rel_source,
                            line=occ.line,
                            rule="BROKEN_ANCHOR",
                            message=f"Anchor '#{decoded_frag}' not found in '{get_rel(target_path)}'.",
                        )
                    )
            elif target_ext in XML_EXTENSIONS:
                valid_ids = load_xml_ids(target_path)
                if valid_ids is not None:
                    # DITA allows `#./elem_id` for current topic
                    lookup_id = decoded_frag[2:] if decoded_frag.startswith("./") else decoded_frag
                    if lookup_id not in valid_ids:
                        report.findings.append(
                            Finding(
                                file=occ.rel_source,
                                line=occ.line,
                                rule="BROKEN_ANCHOR",
                                message=f"XML/DITA ID '#{decoded_frag}' not found in '{get_rel(target_path)}'.",
                            )
                        )

    # Phase 3: Probe unique external URLs concurrently when enabled
    if check_external and external_occurrences:
        report.external_links_checked = sum(len(v) for v in external_occurrences.values())
        workers = max(1, min(max_workers, len(external_occurrences)))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            future_map = {
                pool.submit(probe_external_url, url, timeout): url
                for url in external_occurrences
            }
            for future in as_completed(future_map):
                url = future_map[future]
                ok, detail = future.result()
                if not ok:
                    for occ in external_occurrences[url]:
                        report.findings.append(
                            Finding(
                                file=occ.rel_source,
                                line=occ.line,
                                rule="BROKEN_EXTERNAL_LINK",
                                message=f"External URL '{url}' failed check ({detail}).",
                            )
                        )

    return report
