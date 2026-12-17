#!/usr/bin/env python3
"""
Package the self-contained static HTML portal inside site/ for browser viewing:
1. Copy openapi.yaml -> site/openapi.yaml.
2. Copy local node_modules/redoc/bundles/redoc.standalone.js -> site/redoc.standalone.js
   for zero external CDN dependencies and offline browser viewing.
3. Render site/api-reference.html mounting the validated OpenAPI 3.0.3 specification
   cleanly via Redoc.init() below the shared portal navigation bar (eliminating SSR
   hydration version mismatches and file:// CORS restrictions).
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = PROJECT_ROOT / "site"
SPEC_PATH = PROJECT_ROOT / "openapi.yaml"
PY_EXAMPLE_SRC = PROJECT_ROOT / "examples" / "quickstart_forecast.py"
REDOC_BUNDLE_SRC = PROJECT_ROOT / "node_modules" / "redoc" / "bundles" / "redoc.standalone.js"
REDOC_BUNDLE_DST = SITE_DIR / "redoc.standalone.js"
REF_HTML = SITE_DIR / "api-reference.html"

API_REFERENCE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Interactive OpenAPI 3.0.3 reference documentation for the Open-Meteo Weather Forecast REST API, rendered locally with Redoc.">
  <title>Interactive API Reference | Open-Meteo Weather REST API</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230369a1'/%3E%3Ccircle cx='13' cy='13' r='5' fill='%23fde047'/%3E%3Cpath d='M11 23h12a4 4 0 0 0 0-8 5.5 5.5 0 0 0-10.6-1.5A3.5 3.5 0 0 0 11 23z' fill='%23ffffff'/%3E%3C/svg%3E">
  <style>
    body {
      margin: 0;
      padding: 0;
      background: #ffffff;
      color: #0f172a;
      font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    }
    .om-portal-bar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem 1.5rem;
      padding: 0.55rem 1.25rem;
      background: #0f172a;
      color: #f8fafc;
      border-bottom: 1px solid #334155;
      font-size: 14px;
    }
    .om-portal-brand {
      color: #f8fafc;
      text-decoration: none;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }
    .om-portal-badge {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      padding: 2px 7px;
      border-radius: 4px;
      background: #0c4a6e;
      color: #38bdf8;
      border: 1px solid #38bdf8;
    }
    .om-portal-nav {
      display: flex;
      flex-wrap: wrap;
      gap: 0.35rem;
    }
    .om-portal-nav a {
      color: #cbd5e1;
      text-decoration: none;
      font-weight: 600;
      padding: 0.35rem 0.7rem;
      border-radius: 4px;
    }
    .om-portal-nav a:hover {
      color: #ffffff;
      background: #1e293b;
    }
    .om-portal-nav a[aria-current="page"] {
      color: #38bdf8;
      border-bottom: 2px solid #38bdf8;
      border-radius: 0;
    }
    .om-portal-bar a:focus-visible {
      outline: 3px solid #38bdf8;
      outline-offset: 3px;
    }
  </style>
</head>
<body>
  <header class="om-portal-bar">
    <a class="om-portal-brand" href="./index.html">
      <span>Open-Meteo Weather API</span>
      <span class="om-portal-badge">OpenAPI 3.0.3</span>
    </a>
    <nav class="om-portal-nav" aria-label="Primary">
      <a href="./index.html">Developer Quickstart</a>
      <a href="./api-reference.html" aria-current="page">Interactive API Reference</a>
      <a href="./openapi.yaml">openapi.yaml</a>
    </nav>
  </header>

  <main id="redoc-container"></main>

  <script src="./redoc.standalone.js"></script>
  <script>
    (function () {
      const spec = __INLINE_OPENAPI_SPEC__;
      Redoc.init(
        spec,
        {
          disableSearch: false,
          hideDownloadButton: false,
          nativeScrollbars: true,
          expandResponses: "200,400",
          theme: {
            colors: {
              primary: { main: "#0369a1" }
            },
            typography: {
              fontFamily: '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif',
              code: {
                fontFamily: '"JetBrains Mono", "Cascadia Code", ui-monospace, Menlo, Consolas, monospace'
              },
              headings: {
                fontFamily: '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif'
              }
            }
          }
        },
        document.getElementById("redoc-container")
      );
    })();
  </script>
</body>
</html>
"""


def main() -> int:
    SITE_DIR.mkdir(parents=True, exist_ok=True)

    if not REDOC_BUNDLE_SRC.is_file():
        print(f"ERROR: Missing Redoc bundle at {REDOC_BUNDLE_SRC}. Run `npm install` first.", file=sys.stderr)
        return 1

    shutil.copy2(SPEC_PATH, SITE_DIR / "openapi.yaml")
    if PY_EXAMPLE_SRC.is_file():
        shutil.copy2(PY_EXAMPLE_SRC, SITE_DIR / "quickstart_forecast.py")
    shutil.copy2(REDOC_BUNDLE_SRC, REDOC_BUNDLE_DST)

    spec_obj = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    spec_json = json.dumps(spec_obj, ensure_ascii=False).replace("</", "<\\/")

    rendered = API_REFERENCE_TEMPLATE.replace("__INLINE_OPENAPI_SPEC__", spec_json)
    REF_HTML.write_text(rendered, encoding="utf-8")

    print(f"Packaged self-contained static portal in {SITE_DIR}:")
    for item in sorted(SITE_DIR.iterdir()):
        print(f"  - site/{item.name} ({item.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
