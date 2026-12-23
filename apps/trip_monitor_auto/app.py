"""Team Standard: FastAPI app for trip_monitor_auto

Exposes /api/health and /api/trips/overview. Uses dependency injection for Repository.
"""
from fastapi import FastAPI, Depends
import os
from .models import HealthOut, OverviewOut
from .persistence import Repository

app = FastAPI()

# Dependency injector for the repository
def get_repository():
    # Allow tests to inject a repo via env or patching
    use_mock = os.getenv("USE_MOCK_BACKEND", "true").lower() == "true"
    if use_mock:
        return Repository(lambda: None)
    return Repository()

@app.get("/api/health", response_model=HealthOut)
def health(repo: Repository = Depends(get_repository)):
    deps = {"postgres": repo.health_check()}
    status = "ok" if deps["postgres"].get("ok") else "error"
    return HealthOut(status=status, dependencies=deps)

@app.get("/api/trips/overview", response_model=OverviewOut)
def trips_overview(repo: Repository = Depends(get_repository)):
    data = repo.overview()
    return OverviewOut(**data)
