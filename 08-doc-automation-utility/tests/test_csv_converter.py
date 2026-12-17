"""Unit tests for CSV-to-Markdown and CSV-to-DITA CALS XML table conversion."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from doccheck.csv_converter import CSVConversionError, convert_csv, convert_csv_file

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_convert_csv_to_markdown_escapes_pipes_and_aligns_columns() -> None:
    csv_input = (
        "Flag,Default,Description\n"
        "--format,text,Select text | json output\n"
        "--timeout,10.0,Timeout in seconds\n"
    )
    md = convert_csv(
        csv_input,
        target_format="markdown",
        align_spec="left,center,right",
        title="CLI Flags",
    )
    lines = md.strip().splitlines()
    assert lines[0] == "**CLI Flags**"
    assert r"Select text \| json output" in md
    sep_line = lines[3]
    parts = [p.strip() for p in sep_line.strip("|").split("|")]
    assert parts[0].startswith(":") and not parts[0].endswith(":")
    assert parts[1].startswith(":") and parts[1].endswith(":")
    assert not parts[2].startswith(":") and parts[2].endswith(":")


def test_convert_csv_to_dita_produces_well_formed_cals_xml_with_escaped_entities() -> None:
    sample_csv = PROJECT_ROOT / "samples" / "tables" / "cli-exit-codes.csv"
    dita_xml = convert_csv_file(
        sample_csv,
        target_format="dita",
        align_spec="center,left,center,left",
        title="doccheck CLI Exit Codes",
        table_id="123-exit-codes",
    )

    # Must parse cleanly as valid XML
    root = ET.fromstring(dita_xml)
    assert root.tag == "table"
    # Leading digits sanitized with tbl_ prefix for valid XML NCName ID
    assert root.attrib["id"] == "tbl_123-exit-codes"
    assert root.findtext("title") == "doccheck CLI Exit Codes"

    tgroup = root.find("tgroup")
    assert tgroup is not None
    assert tgroup.attrib["cols"] == "4"

    colspecs = tgroup.findall("colspec")
    assert [c.attrib["align"] for c in colspecs] == ["center", "left", "center", "left"]

    thead_entries = [e.text for e in tgroup.findall("./thead/row/entry")]
    assert thead_entries == ["Exit Code", "Rule / Condition", "Retry Policy", "Operator Action"]

    tbody_rows = tgroup.findall("./tbody/row")
    assert len(tbody_rows) == 3
    # Verify `<path>` and `&` survived XML entity round-trip cleanly
    assert "<path>" in (tbody_rows[2].findall("entry")[1].text or "")
    assert "&" in (tbody_rows[1].findall("entry")[3].text or "")


def test_convert_csv_rejects_empty_and_ragged_inputs() -> None:
    with pytest.raises(CSVConversionError, match="empty"):
        convert_csv("   \n\n")

    with pytest.raises(CSVConversionError, match="row 2 has 2 column"):
        convert_csv("ColA,ColB,ColC\nonly,two\n")

    with pytest.raises(CSVConversionError, match="Invalid column alignment"):
        convert_csv("A,B\n1,2\n", align_spec="left,diagonal")

    with pytest.raises(CSVConversionError, match="Alignment count"):
        convert_csv("A,B\n1,2\n", align_spec="left")
