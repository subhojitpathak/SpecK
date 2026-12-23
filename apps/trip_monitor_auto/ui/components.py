"""Team Standard: UI component renderers for KPI cards and trend tables

These functions return simple dicts describing the rendered state so unit tests
can assert loading, empty, error, and OK states along with semantic status tokens.
"""
from typing import Any, Dict, List, Optional


def semantic_status_for_value(value: float) -> str:
    if value < 1.0:
        return "critical"
    if value < 3.0:
        return "warning"
    return "good"


def render_kpi_card(label: str, value: Optional[float], loading: bool = False, error: Optional[Exception] = None) -> Dict[str, Any]:
    if loading:
        return {"state": "LOADING", "label": label}
    if error is not None:
        return {"state": "ERROR", "label": label, "message": str(error)}
    if value is None:
        return {"state": "EMPTY", "label": label, "message": "No data"}
    status = semantic_status_for_value(value)
    return {"state": "OK", "label": label, "value": value, "status": status}


def render_trend_table(rows: Optional[List[Dict[str, Any]]], loading: bool = False, error: Optional[Exception] = None) -> Dict[str, Any]:
    if loading:
        return {"state": "LOADING", "rows": []}
    if error is not None:
        return {"state": "ERROR", "message": str(error)}
    if not rows:
        return {"state": "EMPTY", "rows": []}
    # compute trend tokens per row
    for r in rows:
        v = r.get("value", 0)
        r["status"] = semantic_status_for_value(v)
    return {"state": "OK", "rows": rows}
