"""Synchronize all completed portfolio projects (01- through 10-) into 00-portfolio-hub/.

Responsibilities:
1. Parse each project's README.md 5-part Case Study Header verbatim.
2. Bundle compiled static deliverables (HTML builds, PDFs, DOCX, SVGs, PNGs, patches,
   and referenced companion files) into 00-portfolio-hub/deliverables/<project-folder>/
   so every View Deliverable link opens directly in a browser with zero login walls.
3. Render a clean static HTML reference page for 08-doc-automation-utility/ from its
   verified README.md so CLI docs open directly in the browser too.
4. Write the synchronized, schema-valid 00-portfolio-hub/data/projects.json.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import textwrap
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = HUB_DIR.parent
DELIV_ROOT = HUB_DIR / "deliverables"
MANIFEST_PATH = HUB_DIR / "data" / "projects.json"

# Authoritative metadata for all 10 projects (tracks, wave, featured flags,
# accurate verified titles, concise factual 2-sentence summaries, verified tools,
# primary liveUrl inside ./deliverables/, and key quick-access artifacts).
PROJECT_SPECS = [
    {
        "id": 4,
        "folder": "04-before-after-manual-overhaul",
        "title": "Hardware Datasheet Overhaul (DS18B20 Before & After)",
        "wave": 1,
        "provenance": "core",
        "tracks": [
            "enterprise",
            "freelance"
        ],
        "featured": True,
        "summary": "The legacy 22-page Maxim DS18B20 datasheet lacks PDF bookmarks, mixes column layouts, buries seven electrical traps in footnotes, and contains four text errata. This overhaul rebuilds every specification verbatim into a 16-page bookmarked PDF, an editable Word handbook, and a 2-page visual comparison.",
        "cardSummary": "Rebuilt a dense 22-page hardware datasheet verbatim into a 16-page bookmarked PDF, editable Word handbook, and 2-page visual redline.",
        "tools": [
            "python-docx",
            "Print CSS",
            "PyMuPDF",
            "pypdf",
            "Visual Redline"
        ],
        "metric": "22 pp. → 16 pp. · 29 PDF bookmarks · 4 errata fixed",
        "formats": [
            "Comparison PDF",
            "16-pp. PDF",
            "DOCX"
        ],
        "thumbnail": "./assets/thumbnails/04-before-after-manual-overhaul.png",
        "thumbnailAlt": "Side-by-side Before and After visual comparison of the legacy 22-page DS18B20 datasheet and the rebuilt 16-page engineering handbook",
        "liveUrl": "./deliverables/04-before-after-manual-overhaul/comparison-showcase/before-after-comparison.html",
        "sourceUrl": "../04-before-after-manual-overhaul/",
        "extraLinks": [
            {
                "label": "2-Page Visual Comparison (HTML)",
                "url": "./deliverables/04-before-after-manual-overhaul/comparison-showcase/before-after-comparison.html"
            },
            {
                "label": "2-Page Visual Comparison (PDF)",
                "url": "./deliverables/04-before-after-manual-overhaul/comparison-showcase/before-after-comparison.pdf"
            },
            {
                "label": "Rebuilt Handbook (16-pp. PDF)",
                "url": "./deliverables/04-before-after-manual-overhaul/after-deliverables/DS18B20-engineering-handbook.pdf"
            },
            {
                "label": "Editable Word Handbook (.docx)",
                "url": "./deliverables/04-before-after-manual-overhaul/after-deliverables/DS18B20-engineering-handbook.docx"
            },
            {
                "label": "Legacy Source Datasheet (Before PDF)",
                "url": "./deliverables/04-before-after-manual-overhaul/source-before/DS18B20-datasheet-before.pdf"
            }
        ]
    },
    {
        "id": 2,
        "folder": "02-rest-api-reference",
        "title": "REST API Reference & Developer Quickstart (Open-Meteo)",
        "wave": 1,
        "provenance": "build",
        "tracks": [
            "software"
        ],
        "featured": True,
        "summary": "Developers integrating Open-Meteo weather forecasts encounter undocumented edge cases around grid snapping, unit labels, and batch response shapes. This project delivers a live-tested OpenAPI 3.0.3 YAML specification, ten schema-validated JSON payloads, executable curl and Python examples, and a static Redoc portal.",
        "cardSummary": "Live-tested OpenAPI 3.0.3 spec, ten schema-validated payloads, runnable curl/Python examples, and a static Redoc portal.",
        "tools": [
            "OpenAPI 3.0.3",
            "Redoc",
            "Redocly CLI",
            "Python requests",
            "JSON Schema",
            "curl"
        ],
        "metric": "OpenAPI 3.0.3 · 10 live payloads · Redoc",
        "formats": [
            "Redoc HTML",
            "YAML Spec"
        ],
        "thumbnail": "./assets/thumbnails/02-rest-api-reference.png",
        "thumbnailAlt": "Preview of the Open-Meteo REST API developer quickstart and interactive OpenAPI 3.0.3 Redoc portal",
        "liveUrl": "./deliverables/02-rest-api-reference/index.html",
        "sourceUrl": "../02-rest-api-reference/",
        "extraLinks": [
            {
                "label": "Developer Quickstart (HTML)",
                "url": "./deliverables/02-rest-api-reference/index.html"
            },
            {
                "label": "Interactive Redoc API Reference",
                "url": "./deliverables/02-rest-api-reference/api-reference.html"
            },
            {
                "label": "OpenAPI 3.0.3 YAML Spec",
                "url": "./deliverables/02-rest-api-reference/openapi.yaml"
            }
        ]
    },
    {
        "id": 3,
        "folder": "03-dita-xml-manual",
        "title": "Single-Sourced DITA 1.3 XML Manual (Raspberry Pi Server)",
        "wave": 1,
        "provenance": "core",
        "tracks": [
            "enterprise"
        ],
        "featured": True,
        "summary": "Multi-channel technical manuals drift quickly when safety warnings and product variables are duplicated across files. This project compiles nine strict OASIS DITA 1.3 topics with keyref variables, conref safety warnings, and a reltable into both an HTML5 portal and a bookmarked PDF via DITA-OT 4.4.2.",
        "cardSummary": "Nine strict OASIS DITA 1.3 topics with keyref variables and conref warnings compiled to HTML5 and bookmarked PDF via DITA-OT.",
        "tools": [
            "DITA 1.3 XML",
            "DITA-OT 4.4.2",
            "conref / keyref",
            "Apache FOP PDF",
            "HTML5",
            "Java 25"
        ],
        "metric": "9 DITA topics · conref & keyref · 11-pp. PDF",
        "formats": [
            "HTML5",
            "Bookmarked PDF"
        ],
        "thumbnail": "./assets/thumbnails/03-dita-xml-manual.png",
        "thumbnailAlt": "Preview of the compiled DITA 1.3 HTML5 Raspberry Pi headless server manual",
        "liveUrl": "./deliverables/03-dita-xml-manual/html5/index.html",
        "sourceUrl": "../03-dita-xml-manual/",
        "extraLinks": [
            {
                "label": "Compiled HTML5 Manual",
                "url": "./deliverables/03-dita-xml-manual/html5/index.html"
            },
            {
                "label": "Bookmarked PDF Manual",
                "url": "./deliverables/03-dita-xml-manual/pdf/manual.pdf"
            }
        ]
    },
    {
        "id": 8,
        "folder": "08-doc-automation-utility",
        "title": "doccheck — Python Documentation Linter & CLI Guide",
        "wave": 2,
        "provenance": "build",
        "tracks": [
            "software"
        ],
        "featured": False,
        "summary": "Manual reviews across growing Markdown and DITA repositories miss broken relative links, skipped heading levels, and tedious table formatting errors. This project delivers a zero-dependency Python CLI utility (doccheck) verified by nineteen pytest tests and live portal scans, paired with a complete CLI reference guide.",
        "cardSummary": "Zero-dependency Python CLI checking Markdown/DITA links and headings, converting CSV to tables, and documented with a full CLI guide.",
        "tools": [
            "Python 3",
            "argparse",
            "pytest",
            "DITA CALS XML",
            "CLI Reference"
        ],
        "metric": "Zero-dep Python CLI · 19 pytest tests · DITA CALS",
        "formats": [
            "HTML CLI Guide",
            "Python CLI"
        ],
        "thumbnail": "./assets/thumbnails/08-doc-automation-utility.png",
        "thumbnailAlt": "Preview of the doccheck Python CLI reference documentation covering scan flags, exit codes, and CSV-to-table conversion",
        "liveUrl": "./deliverables/08-doc-automation-utility/index.html",
        "sourceUrl": "../08-doc-automation-utility/",
        "extraLinks": [
            {
                "label": "CLI Reference & Verified Output (HTML)",
                "url": "./deliverables/08-doc-automation-utility/index.html"
            },
            {
                "label": "Sample CSV Fixture",
                "url": "./deliverables/08-doc-automation-utility/samples/tables/cli-exit-codes.csv"
            },
            {
                "label": "Package Manifest (pyproject.toml)",
                "url": "./deliverables/08-doc-automation-utility/pyproject.toml"
            }
        ]
    },
    {
        "id": 1,
        "folder": "01-docs-as-code-portal",
        "title": "Docs-as-Code Product Portal (MkDocs Material)",
        "wave": 2,
        "provenance": "build",
        "tracks": [
            "software",
            "enterprise",
            "freelance"
        ],
        "featured": False,
        "summary": "Workstation operators and headless Linux administrators configuring Syncthing need structured, verified guidance across architecture, configuration, and recovery workflows. This project delivers a nine-page Diátaxis MkDocs Material portal with two original SVG diagrams, automated link/anchor validation, and a GitHub Actions Pages pipeline.",
        "cardSummary": "Nine-page Diátaxis MkDocs Material operations portal with two original SVG diagrams, automated link checks, and GitHub Actions CI.",
        "tools": [
            "MkDocs Material",
            "Diátaxis",
            "SVG",
            "Markdown",
            "Python QA",
            "GitHub Actions"
        ],
        "metric": "9 Diátaxis pages · 2 SVGs · 542 links verified",
        "formats": [
            "HTML Portal",
            "2× SVG"
        ],
        "thumbnail": "./assets/thumbnails/01-docs-as-code-portal.png",
        "thumbnailAlt": "Preview of the Syncthing Operations and Administration MkDocs Material portal showing the System Architecture Overview and Diátaxis navigation table",
        "liveUrl": "./deliverables/01-docs-as-code-portal/index.html",
        "sourceUrl": "../01-docs-as-code-portal/",
        "extraLinks": [
            {
                "label": "Open Static Portal (HTML)",
                "url": "./deliverables/01-docs-as-code-portal/index.html"
            },
            {
                "label": "Architecture SVG",
                "url": "./deliverables/01-docs-as-code-portal/assets/images/syncthing-architecture.svg"
            },
            {
                "label": "Sync Flow SVG",
                "url": "./deliverables/01-docs-as-code-portal/assets/images/syncthing-sync-flow.svg"
            }
        ]
    },
    {
        "id": 5,
        "folder": "05-visual-architecture-pack",
        "title": "System Architecture Diagrams & Quick-Start Card",
        "wave": 2,
        "provenance": "core",
        "tracks": [
            "enterprise",
            "freelance"
        ],
        "featured": False,
        "summary": "Tracing decentralized peer discovery, relay fallback, and conflict triage logic from prose alone slows down onboarding and troubleshooting. This pack delivers three original accessible SVG diagrams with numbered callouts, 2x PNG previews, and a print-ready 2-page Quick-Start Reference Card PDF.",
        "cardSummary": "Three accessible vector SVG architecture and triage diagrams paired with 2× PNG previews and a print-ready 2-page reference PDF.",
        "tools": [
            "SVG 1.1",
            "Diagrams-as-Code",
            "Print CSS",
            "Chromium PDF",
            "WCAG Accessibility"
        ],
        "metric": "3 original SVGs · 2× PNGs · 2-pp. Reference Card PDF",
        "formats": [
            "2-pp. PDF",
            "3× SVG"
        ],
        "thumbnail": "./assets/thumbnails/05-visual-architecture-pack.png",
        "thumbnailAlt": "Vector system architecture diagram illustrating Syncthing decentralized P2P sync, discovery, and relay network planes",
        "liveUrl": "./deliverables/05-visual-architecture-pack/reference-card/quick-start-reference-card.html",
        "sourceUrl": "../05-visual-architecture-pack/",
        "extraLinks": [
            {
                "label": "2-Page Quick-Start Card (HTML)",
                "url": "./deliverables/05-visual-architecture-pack/reference-card/quick-start-reference-card.html"
            },
            {
                "label": "2-Page Quick-Start Card (PDF)",
                "url": "./deliverables/05-visual-architecture-pack/reference-card/quick-start-reference-card.pdf"
            },
            {
                "label": "System Architecture SVG",
                "url": "./deliverables/05-visual-architecture-pack/diagrams/svg/01-system-architecture.svg"
            },
            {
                "label": "Sync Pipeline SVG",
                "url": "./deliverables/05-visual-architecture-pack/diagrams/svg/02-sync-discovery-pipeline.svg"
            },
            {
                "label": "Conflict Decision Tree SVG",
                "url": "./deliverables/05-visual-architecture-pack/diagrams/svg/03-conflict-decision-tree.svg"
            }
        ]
    },
    {
        "id": 6,
        "folder": "06-release-notes-series",
        "title": "Release Notes Series & Commit-to-Copy Audit",
        "wave": 3,
        "provenance": "core",
        "tracks": [
            "software"
        ],
        "featured": False,
        "summary": "Auto-generated GitHub release lists bury security fixes and operator migration notices inside terse engineering commit titles. This series audits authentic GitHub API commit diffs across v2.1.6, v2.1.7, and v2.2.0 into customer-facing release notes, a five-item Source-to-Draft rationale table, and a filterable HTML showcase.",
        "cardSummary": "Translated raw Git commit diffs across three releases (v2.1.6–v2.2.0) into customer-facing notes, an editorial diff table, and HTML showcase.",
        "tools": [
            "GitHub API",
            "Keep a Changelog",
            "Markdown",
            "HTML5/CSS",
            "Vanilla JS"
        ],
        "metric": "3 releases (v2.1.6–v2.2.0) · 5-item editorial diff",
        "formats": [
            "HTML Showcase",
            "CHANGELOG.md"
        ],
        "thumbnail": "./assets/thumbnails/06-release-notes-series.png",
        "thumbnailAlt": "Preview of the filterable customer-facing release notes and Source-to-Draft HTML showcase",
        "liveUrl": "./deliverables/06-release-notes-series/html/index.html",
        "sourceUrl": "../06-release-notes-series/",
        "extraLinks": [
            {
                "label": "Interactive Changelog Showcase (HTML)",
                "url": "./deliverables/06-release-notes-series/html/index.html"
            },
            {
                "label": "Consolidated CHANGELOG.md",
                "url": "./deliverables/06-release-notes-series/releases/CHANGELOG.md"
            },
            {
                "label": "Source-to-Draft Audit Table (MD)",
                "url": "./deliverables/06-release-notes-series/source-to-draft-comparison.md"
            }
        ]
    },
    {
        "id": 7,
        "folder": "07-compliance-sop-playbook",
        "title": "Documentation Review, Approval & Release SOP (ISO 9001 / SOC 2)",
        "wave": 3,
        "provenance": "core",
        "tracks": [
            "enterprise",
            "freelance"
        ],
        "featured": False,
        "summary": "Regulated engineering teams need auditable review gates, clear role accountability, and rollback controls to satisfy ISO 9001 Clause 7.5 and SOC 2 CC8.1 audits. This playbook delivers a controlled 10-page SOP (DOCX + bookmarked PDF), an original 1-page SVG lifecycle flowchart, and a 1-page Pre-Release QA Checklist.",
        "cardSummary": "Controlled 10-page ISO 9001/SOC 2 SOP (DOCX + PDF) with RACI matrix, 1-page SVG lifecycle flowchart, and 1-page QA checklist.",
        "tools": [
            "python-docx",
            "SVG 1.1",
            "RACI Matrix",
            "ISO 9001 / SOC 2",
            "Print CSS",
            "PyMuPDF"
        ],
        "metric": "10-pp. SOP (32 bookmarks) · 1-pp. SVG · QA Checklist",
        "formats": [
            "10-pp. PDF",
            "DOCX",
            "SVG",
            "Checklist"
        ],
        "thumbnail": "./assets/thumbnails/07-compliance-sop-playbook.png",
        "thumbnailAlt": "Four-swimlane enterprise SOP lifecycle flowchart showing quality gates G0 through G5, rework loops, and the emergency hotfix path",
        "liveUrl": "./deliverables/07-compliance-sop-playbook/deliverables/sop.html",
        "sourceUrl": "../07-compliance-sop-playbook/",
        "extraLinks": [
            {
                "label": "Controlled SOP (HTML)",
                "url": "./deliverables/07-compliance-sop-playbook/deliverables/sop.html"
            },
            {
                "label": "Controlled SOP (10-pp. Bookmarked PDF)",
                "url": "./deliverables/07-compliance-sop-playbook/deliverables/SOP-DOC-001-review-approval-release.pdf"
            },
            {
                "label": "Editable SOP (.docx)",
                "url": "./deliverables/07-compliance-sop-playbook/deliverables/SOP-DOC-001-review-approval-release.docx"
            },
            {
                "label": "1-Page Lifecycle Flowchart (SVG)",
                "url": "./deliverables/07-compliance-sop-playbook/diagrams/doc-release-lifecycle-flowchart.svg"
            },
            {
                "label": "1-Page Pre-Release QA Checklist (PDF)",
                "url": "./deliverables/07-compliance-sop-playbook/checklist/pre-release-qa-checklist.pdf"
            }
        ]
    },
    {
        "id": 9,
        "folder": "09-ai-draft-audit",
        "title": "Technical Fact-Check & RAG-Ready Rewrite",
        "wave": 3,
        "provenance": "learning",
        "tracks": [
            "software",
            "enterprise"
        ],
        "featured": False,
        "summary": "Unverified AI technical drafts frequently inject plausible syntax errors and silent data-loss traps such as Staggered maxAge unit mismatches. This project audits an unedited technical draft against upstream documentation, logs twelve defects in HTML/PDF reports, and rewrites the guide for clean retrieval (RAG).",
        "cardSummary": "Fact-checked an unverified technical draft against upstream docs, logging 12 defects in HTML/PDF reports and rewriting a RAG-ready guide.",
        "tools": [
            "Empirical Audit",
            "RAG Architecture",
            "HTML/PDF",
            "Chromium PDF",
            "Python QA"
        ],
        "metric": "12 defects logged · HTML & 5-pp. PDF · RAG guide",
        "formats": [
            "HTML Report",
            "5-pp. PDF",
            "RAG Guide"
        ],
        "thumbnail": "./assets/thumbnails/09-ai-draft-audit.png",
        "thumbnailAlt": "Preview of the side-by-side Draft vs. Verified Revision technical accuracy audit report",
        "liveUrl": "./deliverables/09-ai-draft-audit/report/audit-comparison.html",
        "sourceUrl": "../09-ai-draft-audit/",
        "extraLinks": [
            {
                "label": "Side-by-Side Audit Report (HTML)",
                "url": "./deliverables/09-ai-draft-audit/report/audit-comparison.html"
            },
            {
                "label": "Side-by-Side Audit Report (PDF)",
                "url": "./deliverables/09-ai-draft-audit/report/audit-comparison.pdf"
            },
            {
                "label": "Final Retrieval-Ready Guide (MD)",
                "url": "./deliverables/09-ai-draft-audit/03-final-retrieval-ready-guide.md"
            }
        ]
    },
    {
        "id": 10,
        "folder": "10-in-app-microcopy-pack",
        "title": "In-App Error Recovery & UX Microcopy Pack",
        "wave": 3,
        "provenance": "learning",
        "tracks": [
            "freelance"
        ],
        "featured": False,
        "summary": "Dense empty states and terse sync errors force desktop users and server admins out of the interface to search forums. Grounded in real upstream UI strings, this pack pairs three annotated SVG screen mockups with a 16-item Microcopy Matrix, a 5-step onboarding checklist, and an interactive HTML/PDF showcase.",
        "cardSummary": "Rewrote 16 web-app alerts, tooltips, and empty states with 3 annotated SVG mockups, an onboarding checklist, and HTML/PDF showcase.",
        "tools": [
            "UX Microcopy",
            "SVG Mockups",
            "HTML5/CSS",
            "Vanilla JS",
            "Chromium PDF"
        ],
        "metric": "3 SVG mockups · 16 strings · 6-pp. PDF showcase",
        "formats": [
            "HTML Showcase",
            "6-pp. PDF",
            "3× SVG"
        ],
        "thumbnail": "./assets/thumbnails/10-in-app-microcopy-pack.png",
        "thumbnailAlt": "Annotated web UI error-recovery alert screen mockup with numbered microcopy callouts",
        "liveUrl": "./deliverables/10-in-app-microcopy-pack/showcase/index.html",
        "sourceUrl": "../10-in-app-microcopy-pack/",
        "extraLinks": [
            {
                "label": "Interactive Microcopy Showcase (HTML)",
                "url": "./deliverables/10-in-app-microcopy-pack/showcase/index.html"
            },
            {
                "label": "Compiled Microcopy Pack (PDF)",
                "url": "./deliverables/10-in-app-microcopy-pack/showcase/in-app-microcopy-pack.pdf"
            },
            {
                "label": "Microcopy Matrix (MD)",
                "url": "./deliverables/10-in-app-microcopy-pack/microcopy-matrix.md"
            }
        ]
    }
]


def strip_markdown_inline(text: str) -> str:
    """Convert inline Markdown formatting cleanly to plain prose for modal text nodes."""
    # Replace markdown links [label](url) -> label
    out = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Remove bullet prefixes on list lines and join cleanly with semicolons
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    if lines and all(ln.startswith("- ") for ln in lines):
        cleaned = [ln[2:].strip() for ln in lines]
        out = " | ".join(cleaned)
    else:
        out = " ".join(lines)
    # Strip backticks and bold/italic markers
    out = re.sub(r"`([^`]+)`", r"\1", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"\1", out)
    out = re.sub(r"\*([^*]+)\*", r"\1", out)
    return re.sub(r"\s+", " ", out).strip()


def parse_case_study(readme_path: Path) -> dict[str, str]:
    """Extract the 5 mandatory Case Study Header subsections verbatim from a project README.md."""
    text = readme_path.read_text(encoding="utf-8")
    m = re.search(r"## Case Study\s*\n(.*?)(?=\n---|\n## |\Z)", text, re.DOTALL)
    if not m:
        raise ValueError(f"Missing '## Case Study' section in {readme_path}")
    block = m.group(1)

    key_map = {
        "Project Goal & Audience": "projectGoalAndAudience",
        "Scope & Ownership": "scopeAndOwnership",
        "Tools & Workflow": "toolsAndWorkflow",
        "Key Editorial Decisions": "keyEditorialDecisions",
        "Deliverable Links": "deliverableLinks",
    }
    parsed: dict[str, str] = {}
    parts = re.split(r"^###\s+(.+?)\s*$", block, flags=re.MULTILINE)
    # parts: [preamble, heading1, body1, heading2, body2, ...]
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        if heading in key_map:
            parsed[key_map[heading]] = strip_markdown_inline(body)

    missing = [k for k in key_map.values() if not parsed.get(k)]
    if missing:
        raise ValueError(f"Missing Case Study subsections {missing} in {readme_path}")
    return parsed


def copy_clean(src: Path, dst: Path) -> None:
    if src.is_dir():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def render_inline_md_html(text: str) -> str:
    """Render safe inline Markdown (code spans, bold, italic, links) to HTML."""
    tokens: list[tuple[str, str]] = []

    def hold(raw_html: str) -> str:
        key = f"@@TOK{len(tokens)}@@"
        tokens.append((key, raw_html))
        return key

    # Double-backtick inline code first (handles literal backticks inside spans),
    # then single-backtick inline code so brackets/asterisks stay literal
    def repl_code(m: re.Match[str]) -> str:
        return hold(f"<code>{html.escape(m.group(1))}</code>")

    s = re.sub(r"``\s*(.+?)\s*``", repl_code, text)
    s = re.sub(r"`([^`]+)`", repl_code, s)

    # Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        lbl = html.escape(m.group(1))
        url = m.group(2).strip()
        if url.startswith("../01-docs-as-code-portal"):
            url = "../01-docs-as-code-portal/index.html"
        return hold(f'<a href="{html.escape(url)}">{lbl}</a>')

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, s)
    s = html.escape(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)

    for key, val in reversed(tokens):
        s = s.replace(key, val)
    return s


def build_project08_html(src_dir: Path, dst_dir: Path) -> None:
    """Compile 08-doc-automation-utility/README.md into a crisp, zero-dependency
    static HTML reference page inside deliverables/08-doc-automation-utility/index.html,
    bundling referenced source/sample files so every link resolves with HTTP 200.
    """
    dst_dir.mkdir(parents=True, exist_ok=True)
    for rel in ("pyproject.toml",):
        copy_clean(src_dir / rel, dst_dir / rel)
    for folder in ("samples", "src", "tests"):
        src_sub = src_dir / folder
        if src_sub.exists():
            if (dst_dir / folder).exists():
                shutil.rmtree(dst_dir / folder)
            shutil.copytree(
                src_sub,
                dst_dir / folder,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "*.egg-info"),
            )

    md_lines = (src_dir / "README.md").read_text(encoding="utf-8").splitlines()
    html_blocks: list[str] = []
    i = 0
    n = len(md_lines)

    while i < n:
        line = md_lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip() or "text"
            code_lines: list[str] = []
            i += 1
            while i < n and not md_lines[i].strip().startswith("```"):
                code_lines.append(md_lines[i])
                i += 1
            i += 1  # skip closing fence
            code_text = textwrap.dedent("\n".join(code_lines))
            html_blocks.append(
                f'<pre class="code-block" data-lang="{html.escape(lang)}"><code>{html.escape(code_text)}</code></pre>'
            )
            continue

        # Horizontal rule
        if stripped == "---":
            html_blocks.append("<hr>")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            htxt = hm.group(2).strip()
            slug = re.sub(r"[^a-z0-9]+", "-", htxt.lower()).strip("-")
            html_blocks.append(f'<h{lvl} id="{slug}">{render_inline_md_html(htxt)}</h{lvl}>')
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", md_lines[i + 1].strip()):
            def split_cells(row_line: str) -> list[str]:
                inner = row_line.strip().strip("|")
                return [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", inner)]

            hdr_cells = split_cells(stripped)
            i += 2
            body_rows: list[list[str]] = []
            while i < n and md_lines[i].strip().startswith("|"):
                body_rows.append(split_cells(md_lines[i]))
                i += 1
            t_parts = ['<div class="table-wrap"><table><thead><tr>']
            for hc in hdr_cells:
                t_parts.append(f"<th>{render_inline_md_html(hc)}</th>")
            t_parts.append("</tr></thead><tbody>")
            for r in body_rows:
                t_parts.append("<tr>" + "".join(f"<td>{render_inline_md_html(c)}</td>" for c in r) + "</tr>")
            t_parts.append("</tbody></table></div>")
            html_blocks.append("".join(t_parts))
            continue

        # Unordered list
        if stripped.startswith("- "):
            items: list[str] = []
            while i < n and md_lines[i].strip().startswith("- "):
                items.append(f"<li>{render_inline_md_html(md_lines[i].strip()[2:])}</li>")
                i += 1
            html_blocks.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", md_lines[i].strip()):
                items.append(f"<li>{render_inline_md_html(re.sub(r'^\d+\.\s+', '', md_lines[i].strip()))}</li>")
                i += 1
            html_blocks.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Blockquote
        if stripped.startswith("> "):
            qlines: list[str] = []
            while i < n and md_lines[i].strip().startswith("> "):
                qlines.append(md_lines[i].strip()[2:])
                i += 1
            html_blocks.append(f"<blockquote><p>{render_inline_md_html(' '.join(qlines))}</p></blockquote>")
            continue

        # Paragraph
        plines: list[str] = [stripped]
        i += 1
        while (
            i < n
            and md_lines[i].strip()
            and not md_lines[i].strip().startswith(("#", "```", "|", "- ", "> ", "---"))
            and not re.match(r"^\d+\.\s+", md_lines[i].strip())
        ):
            plines.append(md_lines[i].strip())
            i += 1
        html_blocks.append(f"<p>{render_inline_md_html(' '.join(plines))}</p>")

    page_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <title>doccheck — Documentation Automation Utility Reference</title>
  <style>
    :root {{
      --bg: #f8fafc; --surface: #ffffff; --ink: #0f172a; --muted: #475569;
      --accent: #0369a1; --navy: #0f2942; --border: #cbd5e1; --code-bg: #0f172a; --code-ink: #e2e8f0;
      --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      --font-mono: ui-monospace, "Cascadia Code", Consolas, monospace;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0b1120; --surface: #111827; --ink: #f1f5f9; --muted: #94a3b8;
        --accent: #38bdf8; --navy: #0284c7; --border: #334155; --code-bg: #020617; --code-ink: #e2e8f0;
      }}
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: var(--font-sans); background: var(--bg); color: var(--ink); line-height: 1.62;
    }}
    .topbar {{
      background: #0f2942; color: #ffffff; padding: 14px 20px; border-bottom: 3px solid #0284c7;
    }}
    .topbar-inner {{
      max-width: 960px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;
    }}
    .topbar a {{ color: #bae6fd; text-decoration: none; font-weight: 600; font-size: 0.92rem; }}
    .topbar a:hover {{ text-decoration: underline; }}
    main {{
      max-width: 960px; margin: 24px auto 48px; background: var(--surface); border: 1px solid var(--border);
      border-radius: 10px; padding: 28px 32px;
    }}
    h1 {{ margin-top: 0; font-size: 1.75rem; border-bottom: 2px solid var(--accent); padding-bottom: 8px; }}
    h2 {{ margin-top: 2rem; font-size: 1.32rem; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 4px; }}
    h3 {{ margin-top: 1.35rem; font-size: 1.06rem; }}
    a {{ color: var(--accent); }}
    code {{
      font-family: var(--font-mono); font-size: 0.88em; background: color-mix(in srgb, var(--border) 35%, transparent);
      padding: 0.12em 0.36em; border-radius: 4px;
    }}
    pre.code-block {{
      background: var(--code-bg); color: var(--code-ink); padding: 14px 16px; border-radius: 8px;
      overflow-x: auto; font-size: 0.85rem; line-height: 1.48; border: 1px solid #334155;
    }}
    pre.code-block code {{ background: none; padding: 0; color: inherit; font-size: inherit; }}
    .table-wrap {{ overflow-x: auto; margin: 14px 0; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    th, td {{ border: 1px solid var(--border); padding: 8px 10px; text-align: left; vertical-align: top; }}
    thead th {{ background: #0f2942; color: #ffffff; }}
    tbody tr:nth-child(even) {{ background: color-mix(in srgb, var(--border) 18%, transparent); }}
    blockquote {{
      margin: 14px 0; padding: 10px 14px; border-left: 4px solid var(--accent);
      background: color-mix(in srgb, var(--accent) 10%, transparent); border-radius: 0 6px 6px 0;
    }}
    hr {{ border: 0; border-top: 1px solid var(--border); margin: 22px 0; }}
    @media (max-width: 640px) {{ main {{ padding: 18px 16px; margin: 12px; }} }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <strong>doccheck — Python Documentation Linter &amp; CLI Reference</strong>
      <a href="../../samples.html">Back to Projects</a>
    </div>
  </header>
  <main>
    {chr(10).join(html_blocks)}
  </main>
  <footer style="max-width:960px;margin:0 auto 32px;padding:0 16px;font-size:0.85rem;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;">
    <span>Authored by Armen Vardanyan · Technical Writing Portfolio</span>
    <span>Zero-dependency Python 3.10+ CLI · 19 pytest tests</span>
  </footer>
</body>
</html>
"""
    (dst_dir / "index.html").write_text(page_html, encoding="utf-8")


def bundle_project(folder: str) -> None:
    src = REPO_ROOT / folder
    dst = DELIV_ROOT / folder
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)

    if folder == "01-docs-as-code-portal":
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src / "site", dst, ignore=shutil.ignore_patterns("404.html"))

    elif folder == "02-rest-api-reference":
        copy_clean(src / "site", dst)

    elif folder == "03-dita-xml-manual":
        copy_clean(src / "out" / "html5", dst / "html5")
        copy_clean(src / "out" / "pdf" / "manual.pdf", dst / "pdf" / "manual.pdf")

    elif folder == "04-before-after-manual-overhaul":
        copy_clean(src / "comparison-showcase", dst / "comparison-showcase")
        copy_clean(src / "after-deliverables", dst / "after-deliverables")
        copy_clean(src / "source-before" / "DS18B20-datasheet-before.pdf", dst / "source-before" / "DS18B20-datasheet-before.pdf")

    elif folder == "05-visual-architecture-pack":
        copy_clean(src / "reference-card", dst / "reference-card")
        copy_clean(src / "diagrams", dst / "diagrams")

    elif folder == "06-release-notes-series":
        copy_clean(src / "html", dst / "html")
        copy_clean(src / "releases", dst / "releases")
        copy_clean(src / "raw-commits" / "fetch-manifest.json", dst / "raw-commits" / "fetch-manifest.json")
        copy_clean(src / "source-to-draft-comparison.md", dst / "source-to-draft-comparison.md")

    elif folder == "07-compliance-sop-playbook":
        copy_clean(src / "deliverables", dst / "deliverables")
        copy_clean(src / "diagrams", dst / "diagrams")
        copy_clean(src / "checklist", dst / "checklist")

    elif folder == "08-doc-automation-utility":
        build_project08_html(src, dst)

    elif folder == "09-ai-draft-audit":
        copy_clean(src / "report", dst / "report")
        for f in ("01-raw-ai-draft.md", "02-audit-comparison.md", "03-final-retrieval-ready-guide.md"):
            copy_clean(src / f, dst / f)

    elif folder == "10-in-app-microcopy-pack":
        copy_clean(src / "showcase", dst / "showcase")
        copy_clean(src / "mockups", dst / "mockups")
        for f in ("README.md", "microcopy-matrix.md", "onboarding-checklist.md"):
            copy_clean(src / f, dst / f)
    else:
        raise ValueError(f"Unhandled project folder: {folder}")


def main() -> int:
    DELIV_ROOT.mkdir(parents=True, exist_ok=True)
    manifest: list[dict] = []

    for spec in PROJECT_SPECS:
        folder = spec["folder"]
        proj_dir = REPO_ROOT / folder
        readme = proj_dir / "README.md"

        is_complete = readme.exists()
        status = "Published" if is_complete else "In Progress"

        case_study = parse_case_study(readme) if readme.exists() else {}
        if is_complete:
            bundle_project(folder)

        # Compute bundled static byte size
        bundled_dir = DELIV_ROOT / folder
        total_bytes = sum(p.stat().st_size for p in bundled_dir.rglob("*") if p.is_file()) if bundled_dir.exists() else 0
        file_count = sum(1 for p in bundled_dir.rglob("*") if p.is_file()) if bundled_dir.exists() else 0

        entry = {
            "id": spec["id"],
            "folder": folder,
            "title": spec["title"],
            "wave": spec["wave"],
            "provenance": spec["provenance"],
            "tracks": spec["tracks"],
            "featured": spec["featured"],
            "status": status,
            "summary": spec["summary"],
            "cardSummary": spec["cardSummary"],
            "tools": spec["tools"],
            "metric": spec["metric"],
            "formats": spec["formats"],
            "thumbnail": spec["thumbnail"],
            "thumbnailAlt": spec["thumbnailAlt"],
            "liveUrl": spec["liveUrl"],
            "sourceUrl": spec["sourceUrl"],
            "extraLinks": spec["extraLinks"],
            "caseStudy": case_study,
        }
        manifest.append(entry)
        print(f"SYNCED [{status:9s}] {folder}: {file_count} bundled files ({total_bytes:,} bytes) -> {spec['liveUrl']}")

    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nPASS: Wrote synchronized manifest {MANIFEST_PATH.relative_to(REPO_ROOT)} ({len(manifest)} projects)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
