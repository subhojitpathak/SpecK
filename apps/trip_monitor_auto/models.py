"""Team Standard: Pydantic models for trip_monitor_auto API responses"""
from pydantic import BaseModel
from typing import Any, Dict

class HealthOut(BaseModel):
    status: str
    dependencies: Dict[str, Any]

class OverviewOut(BaseModel):
    total_trips: int
    avg_trip_distance: float
    total_fare_amount: float
    avg_fare_per_mile: float
