"""Team Standard: Postgres persistence helpers and Repository

Provides a Repository with parameterized SQL for saved_filters and trip_alerts
and an overview query against the fully-qualified Unity Catalog table samples.nyctaxi.trips.
"""
from typing import Any, Dict, List, Optional
import os
import json

class FakeConnection:
    """A simple fake connection for tests. It records executed SQL and params and
    can be configured to return rows via `next_result` attribute."""
    def __init__(self, next_result=None, ok=True):
        self.executed = []
        self.next_result = next_result
        self.ok = ok

    def execute(self, sql: str, params: Optional[tuple] = None):
        self.executed.append((sql, params))
        if not self.ok:
            raise Exception("db error")
        return self

    def fetchone(self):
        if isinstance(self.next_result, list):
            return self.next_result[0]
        return self.next_result

    def fetchall(self):
        return self.next_result or []

    def close(self):
        # no-op for fake connection
        return


def get_connection_from_env() -> Any:
    """Return a simple DB-API connection object based on env vars.
    For unit tests, we inject a fake connection instead of relying on real DB.
    """
    # In a real app we would use psycopg or asyncpg and read PGHOST/PGUSER etc.
    # For testability, return None when USE_MOCK_BACKEND is true so callers use MockRepository.
    use_mock = os.getenv("USE_MOCK_BACKEND", "true").lower() == "true"
    if use_mock:
        return None
    # Minimal placeholder for real connection creation.
    raise RuntimeError("Real DB connections are not configured in tests")


class Repository:
    def __init__(self, conn_provider=None):
        # conn_provider is a callable returning a connection object
        self.conn_provider = conn_provider or get_connection_from_env

    def health_check(self) -> Dict[str, Any]:
        conn = self.conn_provider()
        if conn is None:
            # Mock path
            return {"db": "mock", "ok": True}
        try:
            cur = conn.execute("SELECT 1")
            _ = cur.fetchone()
            return {"db": "ok", "ok": True}
        except Exception as e:
            return {"db": "error", "ok": False, "reason": str(e)}

    def overview(self, conn: Any = None) -> Dict[str, Any]:
        # Returns aggregated metrics about trips. Uses fully-qualified UC table name.
        # Avoid exposing PII (pickup_zip, dropoff_zip) — we do not select those columns.
        close_conn = False
        if conn is None:
            conn = self.conn_provider()
            close_conn = True
        if conn is None:
            # Mock data
            return {
                "total_trips": 100,
                "avg_trip_distance": 2.5,
                "total_fare_amount": 350.0,
                "avg_fare_per_mile": 4.0,
            }
        try:
            sql = (
                "SELECT COUNT(*) AS total_trips, "
                "AVG(trip_distance) AS avg_trip_distance, "
                "SUM(fare_amount) AS total_fare_amount, "
                "AVG(fare_amount / NULLIF(trip_distance,0)) AS avg_fare_per_mile "
                "FROM samples.nyctaxi.trips"
            )
            cur = conn.execute(sql)
            row = cur.fetchone()
            return {
                "total_trips": int(row[0]) if row[0] is not None else 0,
                "avg_trip_distance": float(row[1]) if row[1] is not None else 0.0,
                "total_fare_amount": float(row[2]) if row[2] is not None else 0.0,
                "avg_fare_per_mile": float(row[3]) if row[3] is not None else 0.0,
            }
        finally:
            if close_conn:
                try:
                    conn.close()
                except Exception:
                    pass

    # Saved filters
    def create_filter(self, name: str, criteria: Dict[str, Any], conn: Any = None) -> None:
        close_conn = False
        if conn is None:
            conn = self.conn_provider()
            close_conn = True
        if conn is None:
            # Record action in mock
            return
        sql = "INSERT INTO trip_monitor.saved_filters (name, criteria, owner) VALUES (%s, %s, %s)"
        params = (name, json.dumps(criteria), os.getenv("APP_OWNER", "app_sp"))
        conn.execute(sql, params)
        if close_conn:
            conn.close()

    def get_filters(self, conn: Any = None) -> List[Dict[str, Any]]:
        close_conn = False
        if conn is None:
            conn = self.conn_provider()
            close_conn = True
        if conn is None:
            return []
        sql = "SELECT id, name, criteria, owner, created_at FROM trip_monitor.saved_filters ORDER BY created_at DESC"
        cur = conn.execute(sql)
        rows = cur.fetchall()
        results = []
        for r in rows:
            # support both tuple-like rows and dict-like rows; be defensive for tests
            def get(i, default=None):
                try:
                    return r[i]
                except Exception:
                    return default
            results.append({
                "id": get(0),
                "name": get(1),
                "criteria": get(2),
                "owner": get(3),
                "created_at": get(4),
            })
        if close_conn:
            conn.close()
        return results

    # Alerts
    def create_alert(self, name: str, definition: Dict[str, Any], severity: str = "warning", conn: Any = None) -> None:
        close_conn = False
        if conn is None:
            conn = self.conn_provider()
            close_conn = True
        if conn is None:
            return
        sql = "INSERT INTO trip_monitor.trip_alerts (name, definition, severity, owner) VALUES (%s, %s, %s, %s)"
        params = (name, json.dumps(definition), severity, os.getenv("APP_OWNER", "app_sp"))
        conn.execute(sql, params)
        if close_conn:
            conn.close()

    def get_alerts(self, conn: Any = None) -> List[Dict[str, Any]]:
        close_conn = False
        if conn is None:
            conn = self.conn_provider()
            close_conn = True
        if conn is None:
            return []
        sql = "SELECT id, name, definition, severity, is_active, owner, created_at FROM trip_monitor.trip_alerts ORDER BY created_at DESC"
        cur = conn.execute(sql)
        rows = cur.fetchall()
        results = []
        for r in rows:
            def get(i, default=None):
                try:
                    return r[i]
                except Exception:
                    return default
            results.append({
                "id": get(0),
                "name": get(1),
                "definition": get(2),
                "severity": get(3),
                "is_active": bool(get(4, False)),
                "owner": get(5),
                "created_at": get(6),
            })
        if close_conn:
            conn.close()
        return results
