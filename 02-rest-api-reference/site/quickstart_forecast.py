#!/usr/bin/env python3
"""
Verified Python Quickstart Client for the Open-Meteo Weather Forecast API.

Demonstrates:
1. Single-location forecast query (current, hourly, and daily series).
2. Multi-coordinate batch forecast query returning a JSON list.
3. Structured HTTP 4xx/5xx error handling parsing Open-Meteo {"error": true, "reason": "..."}.
"""

from __future__ import annotations

from typing import Any
import requests

BASE_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoAPIError(RuntimeError):
    """Raised when Open-Meteo returns an HTTP error or {"error": true} envelope."""

    def __init__(self, status_code: int, reason: str) -> None:
        super().__init__(f"Open-Meteo HTTP {status_code}: {reason}")
        self.status_code = status_code
        self.reason = reason


def fetch_forecast(params: dict[str, Any], timeout: float = 15.0) -> Any:
    """Execute a GET request against /v1/forecast with structured error extraction."""
    response = requests.get(
        BASE_URL,
        params=params,
        headers={"Accept": "application/json"},
        timeout=timeout,
    )

    payload: Any = None
    if "application/json" in response.headers.get("Content-Type", ""):
        try:
            payload = response.json()
        except ValueError:
            payload = None

    if not response.ok:
        reason = (
            payload.get("reason")
            if isinstance(payload, dict) and payload.get("error")
            else response.text or response.reason
        )
        raise OpenMeteoAPIError(response.status_code, str(reason))

    if isinstance(payload, dict) and payload.get("error") is True:
        raise OpenMeteoAPIError(response.status_code, str(payload.get("reason", "Unknown API error")))

    return payload


def main() -> None:
    # 1. Single-location forecast (Berlin, Germany)
    berlin = fetch_forecast(
        {
            "latitude": 52.52,
            "longitude": 13.41,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
            "hourly": "temperature_2m,precipitation_probability,precipitation,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "Europe/Berlin",
            "forecast_days": 1,
        }
    )

    cur = berlin["current"]
    cur_u = berlin["current_units"]
    print(
        f"Berlin ({berlin['latitude']:.4f}, {berlin['longitude']:.4f}, {berlin['elevation']}m) "
        f"@ {cur['time']} [{berlin['timezone_abbreviation']}]:"
    )
    print(
        f"  Temp: {cur['temperature_2m']}{cur_u['temperature_2m']} "
        f"(Feels like {cur['apparent_temperature']}{cur_u['apparent_temperature']}), "
        f"Humidity: {cur['relative_humidity_2m']}{cur_u['relative_humidity_2m']}, "
        f"Wind: {cur['wind_speed_10m']} {cur_u['wind_speed_10m']}, "
        f"WMO Code: {cur['weather_code']}"
    )

    print("\nFirst 3 hourly forecast rows:")
    hourly = berlin["hourly"]
    for ts, temp, pop in list(
        zip(hourly["time"], hourly["temperature_2m"], hourly["precipitation_probability"])
    )[:3]:
        print(f"  {ts} -> {temp} °C (precip probability: {pop}%)")

    # 2. Multi-location batch request (Berlin + Paris)
    batch = fetch_forecast(
        {
            "latitude": "52.52,48.85",
            "longitude": "13.41,2.35",
            "current": "temperature_2m,wind_speed_10m,weather_code",
            "timezone": "auto",
        }
    )
    print(f"\nBatch forecast returned {len(batch)} locations:")
    for idx, loc in enumerate(batch):
        loc_id = loc.get("location_id", idx)
        print(
            f"  [location_id={loc_id}] tz={loc['timezone']} -> "
            f"{loc['current']['temperature_2m']} {loc['current_units']['temperature_2m']}"
        )


if __name__ == "__main__":
    main()
