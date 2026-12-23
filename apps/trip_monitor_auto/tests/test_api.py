"""Team Standard: tests for FastAPI endpoints using TestClient"""
from fastapi.testclient import TestClient
import os
import sys
from apps.trip_monitor_auto.app import app
from apps.trip_monitor_auto.persistence import Repository, FakeConnection


def test_health_endpoint_returns_ok(monkeypatch):
    # monkeypatch repository dependency to return a repo that reports OK
    def _get_repo():
        return Repository(lambda: None)
    monkeypatch.setattr('apps.trip_monitor_auto.app.get_repository', lambda: _get_repo())
    client = TestClient(app)
    resp = client.get('/api/health')
    assert resp.status_code == 200
    payload = resp.json()
    assert payload['status'] == 'ok'
    assert 'postgres' in payload['dependencies']


def test_trips_overview_returns_metrics(monkeypatch):
    # patch Repository.overview to return deterministic values
    repo = Repository(lambda: None)
    monkeypatch.setattr(repo, 'overview', lambda conn=None: {
        'total_trips': 10,
        'avg_trip_distance': 3.2,
        'total_fare_amount': 120.0,
        'avg_fare_per_mile': 5.0,
    })
    monkeypatch.setattr('apps.trip_monitor_auto.app.get_repository', lambda: repo)
    client = TestClient(app)
    resp = client.get('/api/trips/overview')
    assert resp.status_code == 200
    payload = resp.json()
    assert payload['total_trips'] == 10
    assert abs(payload['avg_trip_distance'] - 3.2) < 1e-6
