#!/usr/bin/env python3
"""
Validate every captured live Open-Meteo JSON response and HTTP error payload
against the OpenAPI 3.0.3 schemas defined in openapi.yaml.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = PROJECT_ROOT / "openapi.yaml"
RESPONSES_DIR = PROJECT_ROOT / "examples" / "responses"


def oas30_to_jsonschema(node: Any) -> Any:
    """Convert OpenAPI 3.0 nullable fields into Draft-7 JSON Schema types for local validation."""
    if isinstance(node, list):
        return [oas30_to_jsonschema(item) for item in node]
    if not isinstance(node, dict):
        return node

    out = {k: oas30_to_jsonschema(v) for k, v in node.items() if k != "example"}
    if out.pop("nullable", False):
        if "type" in out and isinstance(out["type"], str):
            out["type"] = [out["type"], "null"]
            if "enum" in out and None not in out["enum"]:
                out["enum"] = [*out["enum"], None]
        elif "oneOf" in out:
            out["oneOf"] = [*out["oneOf"], {"type": "null"}]
    return out


def main() -> int:
    spec = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    assert spec.get("openapi") == "3.0.3", f"Expected openapi 3.0.3, got {spec.get('openapi')}"

    converted_components = oas30_to_jsonschema(copy.deepcopy(spec["components"]))

    success_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "components": converted_components,
        "oneOf": [
            {"$ref": "#/components/schemas/ForecastResponse"},
            {"$ref": "#/components/schemas/MultiLocationForecastResponse"},
        ],
    }
    error_schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "components": converted_components,
        "$ref": "#/components/schemas/ErrorResponse",
    }

    manifest = json.loads((RESPONSES_DIR / "capture-manifest.json").read_text(encoding="utf-8"))
    failures = 0

    for entry in manifest:
        payload_path = PROJECT_ROOT / entry["saved_file"]
        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        status = entry["http_status_requests"]
        target_schema = success_schema if status == 200 else error_schema

        try:
            jsonschema.validate(instance=payload, schema=target_schema)
            print(f"PASS [{status}] {entry['name']} conforms to OpenAPI 3.0.3 schema")
        except jsonschema.ValidationError as exc:
            failures += 1
            print(f"FAIL [{status}] {entry['name']}: {exc.message}")

    if failures:
        print(f"\n{failures} payload validation error(s) detected.")
        return 1

    print(f"\nAll {len(manifest)} live captured payloads conform to openapi.yaml.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
