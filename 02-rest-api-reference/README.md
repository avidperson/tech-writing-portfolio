# Open-Meteo Weather REST API Reference & Quickstart (`02-rest-api-reference/`)

## Case Study

### Project Goal & Audience
Deliver a contract-verified REST API reference and developer quickstart for backend and frontend engineers integrating Open-Meteo numerical weather prediction forecasts over HTTPS without SDK lock-in or undocumented payload surprises.

### Scope & Ownership
Executed live endpoint probes, hand-authored an OpenAPI 3.0.3 YAML specification (`openapi.yaml`), saved ten verified JSON forecast and HTTP error payloads, wrote executable `curl` and Python `requests` examples, and packaged a static browser portal combining an HTML Quickstart with an interactive Redoc reference.

### Tools & Workflow
Tested live endpoints with `curl` and Python `requests` inside an isolated `.venv`, linted `openapi.yaml` using Redocly CLI (`redocly lint`), validated all ten captured payloads against OpenAPI schemas with `jsonschema`, and verified the static Redoc bundle across desktop and mobile viewports.

### Key Editorial Decisions
Surfaced empirically observed behaviors that commonly break client parsers—grid-cell coordinate snapping, `"mp/h"` unit strings when `wind_speed_unit=mph`, integer epoch timestamps under `timeformat=unixtime`, top-level JSON arrays on multi-coordinate batch queries, and exact `{"error": true, "reason": "..."}` HTTP `400`/`404` envelopes.

### Deliverable Links
- OpenAPI 3.0.3 Spec: [`openapi.yaml`](./openapi.yaml), [`redocly.yaml`](./redocly.yaml)
- Quickstart & Scripts: [`quickstart.md`](./quickstart.md), [`quickstart_forecast.py`](./examples/quickstart_forecast.py), [`capture-manifest.json`](./examples/responses/capture-manifest.json)
- Static Browser Package: [`site/index.html`](./site/index.html), [`site/api-reference.html`](./site/api-reference.html)

---

## Project Contents

| Path | Description |
| :--- | :--- |
| [`openapi.yaml`](./openapi.yaml) | Hand-authored OpenAPI 3.0.3 specification covering `GET /v1/forecast`, `GET /v1/ecmwf`, and `GET /v1/gfs`, 18 reusable query parameters (`past_days` `0..93`, `forecast_days` `0..16`), response schemas, and error envelopes |
| [`quickstart.md`](./quickstart.md) | Markdown Developer Quickstart covering free vs. commercial tiers, rate limits, tested `curl` and Python `requests` examples, sample JSON, and HTTP error-handling table |
| [`site/index.html`](./site/index.html) | Responsive static HTML Developer Quickstart with light/dark theme support, copyable code panels, and sticky-header tables |
| [`site/api-reference.html`](./site/api-reference.html) | Self-contained interactive Redoc API Reference powered by local [`site/redoc.standalone.js`](./site/redoc.standalone.js) |
| [`examples/quickstart_forecast.py`](./examples/quickstart_forecast.py) | Production-ready Python `requests` forecast client with batch support and `OpenMeteoAPIError` handling |
| [`examples/verify_quickstart_examples.py`](./examples/verify_quickstart_examples.py) | Live verification test suite executing documented `curl` and Python snippets |
| [`examples/responses/`](./examples/responses/capture-manifest.json) | 10 live JSON payloads (`200 OK`, `400 Bad Request`, `404 Not Found`) captured via `curl` and `requests` |

---

## Local Verification & Browser Preview

Run all commands from inside `02-rest-api-reference/`:

```powershell
# 1. Lint OpenAPI 3.0.3 specification with Redocly CLI
npm run lint:openapi

# 2. Validate all 10 captured live JSON responses against openapi.yaml schemas
.\.venv\Scripts\python scripts\validate_payloads_against_spec.py

# 3. Execute all documented curl and Python requests examples live
.\.venv\Scripts\python examples\verify_quickstart_examples.py

# 4. Serve the packaged static portal at http://127.0.0.1:8000
python -m http.server 8000 --directory site
```
