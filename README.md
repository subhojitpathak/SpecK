# deviation-analytics (minimal)

This repository contains a minimal FastAPI application for the deviation-analytics service.

Endpoints
- GET /healthz -> returns JSON {"status": "ok", "version": "<app_version>"}

Version source
- The endpoint reports the runtime version resolved in this order:
  1. APP_VERSION environment variable (recommended)
  2. package metadata via importlib.metadata.version('deviation-analytics')
  3. fallback string "unknown"

Run locally
1. Install dependencies: pip install -r requirements.txt
2. Run: uvicorn src.deviation_analytics.app:app --reload --port 8000
3. Check: curl http://localhost:8000/healthz

Tests
- Unit tests are under tests/ and can be run with:

  python -m unittest discover -s tests

Deployment note
- Ensure the runtime environment sets APP_VERSION to a non-empty release identifier (semantic version or commit short hash). If not set, the endpoint will return "unknown" as the version.
