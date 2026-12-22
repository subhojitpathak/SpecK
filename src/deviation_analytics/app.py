"""FastAPI application for deviation-analytics service."""
from fastapi import FastAPI
from . import health


def create_app() -> FastAPI:
    app = FastAPI()

    @app.get("/healthz")
    def healthz():
        payload = health.health_payload()
        return payload

    return app


# module-level application for uvicorn: python -m uvicorn src.deviation_analytics.app:app
app = create_app()
