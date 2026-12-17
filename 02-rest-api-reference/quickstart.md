# Open-Meteo Weather API — Developer Quickstart

Retrieve current weather observations, hourly numerical weather prediction series, and daily aggregations over HTTPS in under two minutes with zero SDK lock-in and no free-tier API key setup.

---

## 1. Access, Base URLs & Rate Limits

Open-Meteo exposes stateless `HTTP GET` JSON endpoints backed by national and global numerical weather prediction (NWP) models, including **ECMWF IFS/AIFS**, **NOAA GFS/HRRR**, and **DWD ICON**.

| Tier | Base URL | Authentication | Quota Limits | License & Usage Scope |
| :--- | :--- | :--- | :--- | :--- |
| **Free Non-Commercial** | `https://api.open-meteo.com` | **None** (omit `apikey`) | `600` / min, `5,000` / hour, `10,000` / day | Non-commercial use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) attribution |
| **Commercial Subscription** | `https://customer-api.open-meteo.com` | `apikey=<YOUR_KEY>` query parameter | Plan-dependent SLA quota | Commercial SaaS, ad-supported apps, and internal business use |

### Core Forecast Endpoints

- **`GET /v1/forecast`** — Automatically blends the highest-resolution regional and global weather models available for each requested coordinate (`1–2 km` local resolution in Europe/North America; `9–11 km` globally).
- **`GET /v1/ecmwf`** — Queries European Centre for Medium-Range Weather Forecasts (`IFS 0.25°` and `AIFS 0.25°`) open data directly.
- **`GET /v1/gfs`** — Queries U.S. NOAA `GFS` global forecasts seamlessly combined with hourly `3 km` `HRRR` updates over North America.

*(Note: Queries requesting large multi-coordinate batches, multi-week `start_date`/`end_date` intervals, or dozens of variables count proportionally as more than `1.0` weighted call against rate-limit buckets.)*

---

## 2. Make Your First Forecast Request

Every forecast request requires WGS84 `latitude` (`-90` to `90`) and `longitude` (`-180` to `180`) plus at least one variable list (`current`, `hourly`, or `daily`) to return weather measurements beyond location metadata.

### Tested `curl` Examples

> **Windows PowerShell Note:** In Windows PowerShell 5.1, `curl` aliases `Invoke-WebRequest`. Invoke `curl.exe` explicitly on Windows, or run `curl` directly in Bash/Zsh on Linux and macOS.

#### Single Location (Current, Hourly & Daily Forecast for Berlin)

```bash
curl -sS "https://api.open-meteo.com/v1/forecast?latitude=52.52&longitude=13.41&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m&hourly=temperature_2m,precipitation_probability,precipitation,wind_speed_10m&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum&timezone=Europe%2FBerlin&forecast_days=1"
```

#### Multi-Coordinate Batch Query (Berlin & Paris in One HTTP Call)

Pass comma-separated lists of equal length to `latitude` and `longitude`. Open-Meteo returns a top-level **JSON array** containing one forecast object per coordinate pair:

```bash
curl -sS "https://api.open-meteo.com/v1/forecast?latitude=52.52,48.85&longitude=13.41,2.35&current=temperature_2m,wind_speed_10m,weather_code&timezone=auto"
```

### Tested Python (`requests`) Example

Save or run [`examples/quickstart_forecast.py`](./examples/quickstart_forecast.py), which parses unit labels dynamically from `current_units`, iterates parallel `hourly` arrays with `zip()`, and extracts structured Open-Meteo `reason` strings on HTTP `4xx`/`5xx` errors:

```python
from typing import Any
import requests

BASE_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoAPIError(RuntimeError):
    def __init__(self, status_code: int, reason: str) -> None:
        super().__init__(f"Open-Meteo HTTP {status_code}: {reason}")
        self.status_code = status_code
        self.reason = reason


def fetch_forecast(params: dict[str, Any], timeout: float = 15.0) -> Any:
    response = requests.get(
        BASE_URL,
        params=params,
        headers={"Accept": "application/json"},
        timeout=timeout,
    )
    payload = (
        response.json()
        if "application/json" in response.headers.get("Content-Type", "")
        else None
    )
    if not response.ok:
        reason = (
            payload.get("reason")
            if isinstance(payload, dict) and payload.get("error")
            else response.reason
        )
        raise OpenMeteoAPIError(response.status_code, str(reason))
    return payload


data = fetch_forecast(
    {
        "latitude": 52.52,
        "longitude": 13.41,
        "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "Europe/Berlin",
        "forecast_days": 1,
    }
)

print(f"Berlin now: {data['current']['temperature_2m']} {data['current_units']['temperature_2m']}")
for ts, temp, pop in list(
    zip(
        data["hourly"]["time"],
        data["hourly"]["temperature_2m"],
        data["hourly"]["precipitation_probability"],
    )
)[:3]:
    print(f"  {ts} -> {temp} °C (precip probability: {pop}%)")
```

---

## 3. Verified Sample JSON Response

Below is a live `200 OK` payload captured from `GET /v1/forecast` (hourly arrays truncated to the first 3 timestamps for readability; see the complete 24-hour capture in [`examples/responses/forecast_berlin_current_hourly_daily.json`](./examples/responses/forecast_berlin_current_hourly_daily.json)):

```json
{
  "latitude": 52.512604,
  "longitude": 13.419517,
  "generationtime_ms": 0.3838539123535156,
  "utc_offset_seconds": 3600,
  "timezone": "Europe/Berlin",
  "timezone_abbreviation": "GMT+1",
  "elevation": 38.0,
  "current_units": {
    "time": "iso8601",
    "interval": "seconds",
    "temperature_2m": "°C",
    "relative_humidity_2m": "%",
    "apparent_temperature": "°C",
    "precipitation": "mm",
    "weather_code": "wmo code",
    "wind_speed_10m": "km/h",
    "wind_direction_10m": "°"
  },
  "current": {
    "time": "2026-12-12T06:30",
    "interval": 900,
    "temperature_2m": 0.8,
    "relative_humidity_2m": 83,
    "apparent_temperature": -3.9,
    "precipitation": 0.0,
    "weather_code": 3,
    "wind_speed_10m": 15.8,
    "wind_direction_10m": 291
  },
  "hourly_units": {
    "time": "iso8601",
    "temperature_2m": "°C",
    "precipitation_probability": "%",
    "precipitation": "mm",
    "wind_speed_10m": "km/h"
  },
  "hourly": {
    "time": ["2026-12-12T00:00", "2026-12-12T01:00", "2026-12-12T02:00"],
    "temperature_2m": [2.1, 1.8, 1.2],
    "precipitation_probability": [0, 0, 0],
    "precipitation": [0.0, 0.0, 0.0],
    "wind_speed_10m": [15.9, 15.3, 15.0]
  },
  "daily_units": {
    "time": "iso8601",
    "weather_code": "wmo code",
    "temperature_2m_max": "°C",
    "temperature_2m_min": "°C",
    "precipitation_sum": "mm"
  },
  "daily": {
    "time": ["2026-12-12"],
    "weather_code": [71],
    "temperature_2m_max": [2.9],
    "temperature_2m_min": [-0.1],
    "precipitation_sum": [2.0]
  }
}
```

### Key Response Parsing Notes

- **Grid-Cell Coordinate Snapping:** Input `52.52, 13.41` resolves to `"latitude": 52.512604, "longitude": 13.419517`, representing the selected weather model grid cell center. Do not assert strict floating-point equality between requested coordinates and returned coordinates.
- **Unit Label Formatting:** Always read display units from `current_units`, `hourly_units`, or `daily_units`. Note that requesting `wind_speed_unit=mph` returns the string `"mp/h"` inside `*_units` (verified in [`examples/responses/forecast_imperial_unixtime.json`](./examples/responses/forecast_imperial_unixtime.json)).
- **UNIX Timestamp Mode (`timeformat=unixtime`):** Changes `time` values from ISO-8601 strings to integer seconds in `GMT+0`. Add `utc_offset_seconds` when rendering local civil times.

---

## 4. HTTP Error-Handling Reference

When validation fails or a route does not exist, Open-Meteo returns `Content-Type: application/json; charset=utf-8` with a two-field error object:

```json
{
  "error": true,
  "reason": "Latitude must be in range of -90 to 90°. Given: 120.0."
}
```

### Verified HTTP Status & Error Scenarios

| HTTP Status | Trigger Condition | Verified Live `reason` Message | Client Recovery Action |
| :-: | :--- | :--- | :--- |
| `400` | `latitude` outside `[-90, 90]` or `longitude` outside `[-180, 180]` | `"Latitude must be in range of -90 to 90°. Given: 120.0."` | Validate WGS84 coordinate bounds client-side before sending requests; do not retry unchanged parameters. |
| `400` | Misspelled or unsupported variable name in `current`, `hourly`, or `daily` | `"Invalid value: Cannot initialize ... from invalid String value invalid_variable_name"` | Validate variable names against the `enum` lists in [`openapi.yaml`](./openapi.yaml); fail fast without retrying. |
| `400` | Unequal list lengths in batch `latitude` and `longitude` parameters | `"Parameter 'latitude' and 'longitude' must have the same number of elements"` | Pair coordinates as `(lat, lon)` tuples before joining into comma-separated query strings. |
| `400` | `end_date` precedes `start_date`, or `past_days` combined with `start_date` | `"End-date must be larger or equals than start-date"` | Enforce `start_date <= end_date` (`YYYY-MM-DD`) and omit `past_days`/`forecast_days` when explicit dates are set. |
| `404` | Unrecognized endpoint path under `/v1/` | `"Not Found"` | Verify endpoint path (`/v1/forecast`, `/v1/ecmwf`, or `/v1/gfs`) against [`openapi.yaml`](./openapi.yaml). |
| `429` | Per-minute (`600`), hourly (`5,000`), or daily (`10,000`) quota exceeded | `"Minutely API request limit exceeded. Please try again in one minute."` | Cache responses for 15–60 minutes, batch coordinates into a single request, and apply exponential backoff (`60s` base delay). |
| `502` / `503` / `504` | Transient upstream gateway or model-store timeout | HTTP gateway status text or JSON `reason` | Retry up to 3 times with jittered exponential backoff (`1s`, `2s`, `4s`) using idempotent `GET` semantics. |
