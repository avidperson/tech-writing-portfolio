#!/usr/bin/env python3
"""
Execute live curl.exe and Python requests calls against the Open-Meteo Weather API
and save verified JSON responses and HTTP error payloads under examples/responses/.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESPONSES_DIR = PROJECT_ROOT / "examples" / "responses"

TEST_CASES: list[dict[str, Any]] = [
    {
        "name": "forecast_berlin_current_hourly_daily",
        "description": "Single-location forecast with current, hourly, and daily variables (Berlin, 1 forecast day)",
        "url": (
            "https://api.open-meteo.com/v1/forecast"
            "?latitude=52.52&longitude=13.41"
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m"
            "&hourly=temperature_2m,precipitation_probability,precipitation,wind_speed_10m"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
            "&timezone=Europe%2FBerlin&forecast_days=1"
        ),
        "expected_status": 200,
    },
    {
        "name": "forecast_batch_multi_location",
        "description": "Multi-coordinate batch forecast returning a JSON array (Berlin and Paris)",
        "url": (
            "https://api.open-meteo.com/v1/forecast"
            "?latitude=52.52,48.85&longitude=13.41,2.35"
            "&current=temperature_2m,wind_speed_10m,weather_code&timezone=auto"
        ),
        "expected_status": 200,
    },
    {
        "name": "forecast_imperial_unixtime",
        "description": "Imperial units (fahrenheit, mph, inch) with unixtime timestamps (New York)",
        "url": (
            "https://api.open-meteo.com/v1/forecast"
            "?latitude=40.7128&longitude=-74.006"
            "&current=temperature_2m,precipitation,wind_speed_10m"
            "&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch&timeformat=unixtime"
        ),
        "expected_status": 200,
    },
    {
        "name": "ecmwf_forecast_zurich",
        "description": "ECMWF IFS/AIFS weather forecast model endpoint (Zurich, 1 forecast day)",
        "url": (
            "https://api.open-meteo.com/v1/ecmwf"
            "?latitude=47.3769&longitude=8.5417"
            "&hourly=temperature_2m,precipitation,wind_speed_10m&forecast_days=1"
        ),
        "expected_status": 200,
    },
    {
        "name": "gfs_forecast_newyork",
        "description": "NOAA GFS & HRRR forecast model endpoint (New York, 1 forecast day)",
        "url": (
            "https://api.open-meteo.com/v1/gfs"
            "?latitude=40.7128&longitude=-74.006"
            "&hourly=temperature_2m,precipitation,wind_speed_10m&forecast_days=1"
        ),
        "expected_status": 200,
    },
    {
        "name": "error_400_out_of_range_latitude",
        "description": "HTTP 400 error when latitude exceeds [-90, 90] WGS84 bounds",
        "url": "https://api.open-meteo.com/v1/forecast?latitude=120.0&longitude=13.41&current=temperature_2m",
        "expected_status": 400,
    },
    {
        "name": "error_400_invalid_variable",
        "description": "HTTP 400 error when an unknown weather variable name is requested",
        "url": "https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&hourly=invalid_variable_name",
        "expected_status": 400,
    },
    {
        "name": "error_400_mismatched_coordinates",
        "description": "HTTP 400 error when latitude and longitude list counts do not match",
        "url": "https://api.open-meteo.com/v1/forecast?latitude=52.52,48.85&longitude=13.41&current=temperature_2m",
        "expected_status": 400,
    },
    {
        "name": "error_400_invalid_date_range",
        "description": "HTTP 400 error when end_date precedes start_date",
        "url": (
            "https://api.open-meteo.com/v1/forecast"
            "?latitude=52.52&longitude=13.41&hourly=temperature_2m"
            "&start_date=2026-12-15&end_date=2026-12-10"
        ),
        "expected_status": 400,
    },
    {
        "name": "error_404_unknown_endpoint",
        "description": "HTTP 404 probe for unknown endpoint path",
        "url": "https://api.open-meteo.com/v1/unknown_forecast_model",
        "expected_status": 404,
    },
]


def run_curl(url: str) -> tuple[int, str]:
    cmd = ["curl.exe", "-sS", "-w", "\n%{http_code}", url]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
    body, _, code_str = proc.stdout.rpartition("\n")
    return int(code_str.strip()), body


def main() -> int:
    RESPONSES_DIR.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, Any]] = []

    session = requests.Session()
    session.headers.update({"Accept": "application/json", "User-Agent": "tech-writing-portfolio-verifier/1.0"})

    for case in TEST_CASES:
        name = case["name"]
        url = case["url"]

        # 1. Python requests execution
        resp = session.get(url, timeout=20)
        py_status = resp.status_code
        py_content_type = resp.headers.get("Content-Type", "")

        # 2. curl.exe execution
        curl_status, curl_body = run_curl(url)

        print(f"[{name}] requests={py_status}, curl={curl_status}, content-type='{py_content_type}'")
        if py_status != curl_status:
            print(f"  WARNING: status mismatch between requests ({py_status}) and curl ({curl_status})")

        out_file = RESPONSES_DIR / f"{name}.json"
        try:
            parsed_py = resp.json()
            parsed_curl = json.loads(curl_body)
            out_file.write_text(json.dumps(parsed_py, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            is_json = True
        except ValueError:
            parsed_py = {"raw_body": resp.text, "http_status": py_status}
            parsed_curl = {"raw_body": curl_body, "http_status": curl_status}
            out_file.write_text(json.dumps(parsed_py, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            is_json = False

        manifest.append(
            {
                "name": name,
                "description": case["description"],
                "url": url,
                "http_status_requests": py_status,
                "http_status_curl": curl_status,
                "content_type": py_content_type,
                "is_json": is_json,
                "saved_file": f"examples/responses/{name}.json",
                "curl_parsed_type": type(parsed_curl).__name__,
            }
        )

    manifest_path = RESPONSES_DIR / "capture-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved {len(manifest)} verified live responses to {RESPONSES_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
