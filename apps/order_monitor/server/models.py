from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, date


class HealthOut(BaseModel):
    status: str = Field(..., example="ok")
    time: datetime


class KpiCard(BaseModel):
    id: str
    label: str
    value: float
    unit: str
    delta: Optional[float] = None
    color_token: str
    source: str
    freshness: datetime


class TrendRow(BaseModel):
    bucket_date: datetime
    total_orders: int
    total_revenue: float
    avg_order_value: float
    status_open: int
    status_closed: int


class SummaryOut(BaseModel):
    kpis: List[KpiCard]
    trend: List[TrendRow]
