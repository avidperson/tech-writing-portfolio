#!/usr/bin/env python3
"""
Automated Verification Runner for Quickstart Code Examples.

Executes:
1. Documented curl commands via curl.exe against live Open-Meteo endpoints.
2. Documented Python client script (examples/quickstart_forecast.py).
3. Structured OpenMeteoAPIError handling against a real HTTP 400 invalid-parameter call.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "examples"))

from quickstart_forecast import OpenMeteoAPIError, fetch_forecast  # noqa: E402


def verify_curl_examples() -> None:
    curl_cases = [
        (
            "Single-location Berlin forecast (curl)",
            "https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41"
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m"
            "&hourly=temperature_2m,precipitation_probability,precipitation,wind_speed_10m"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum"
            "&timezone=Europe%2FBerlin&forecast_days=1",
            200,
            dict,
        ),
        (
            "Multi-location batch forecast (curl)",
            "https://api.open-meteo.com/v1/forecast?latitude=52.52,48.85&longitude=13.41,2.35"
            "&current=temperature_2m,wind_speed_10m,weather_code&timezone=auto",
            200,
            list,
        ),
        (
            "ECMWF IFS/AIFS forecast endpoint (curl)",
            "https://api.open-meteo.com/v1/ecmwf?latitude=47.3769&longitude=8.5417"
            "&hourly=temperature_2m,precipitation,wind_speed_10m&forecast_days=1",
            200,
            dict,
        ),
        (
            "HTTP 400 error inspection (curl)",
            "https://api.open-meteo.com/v1/forecast?latitude=120.0&longitude=13.41&current=temperature_2m",
            400,
            dict,
        ),
    ]

    for label, url, expected_code, expected_type in curl_cases:
        proc = subprocess.run(
            ["curl.exe", "-sS", "-w", "\n%{http_code}", url],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        body, _, status_text = proc.stdout.rpartition("\n")
        status_code = int(status_text.strip())
        parsed = json.loads(body)
        assert status_code == expected_code, f"{label}: expected HTTP {expected_code}, got {status_code}"
        assert isinstance(parsed, expected_type), f"{label}: expected {expected_type}, got {type(parsed)}"
        print(f"PASS: {label} -> HTTP {status_code}")


def verify_python_script() -> None:
    proc = subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "examples" / "quickstart_forecast.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert "Berlin (" in proc.stdout and "Batch forecast returned 2 locations:" in proc.stdout
    print("PASS: examples/quickstart_forecast.py executed cleanly (exit code 0)")


def verify_error_handler() -> None:
    try:
        fetch_forecast({"latitude": 120.0, "longitude": 13.41, "current": "temperature_2m"})
    except OpenMeteoAPIError as err:
        assert err.status_code == 400
        assert "-90 to 90" in err.reason
        print(f"PASS: OpenMeteoAPIError caught HTTP 400 cleanly -> '{err.reason}'")
        return
    raise AssertionError("Expected OpenMeteoAPIError for out-of-range latitude=120.0")


def main() -> int:
    verify_curl_examples()
    verify_python_script()
    verify_error_handler()
    print("\nALL QUICKSTART CODE EXAMPLES VERIFIED SUCCESSFULLY.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
