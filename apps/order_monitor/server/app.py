from fastapi import FastAPI
from .models import HealthOut, SummaryOut, KpiCard, TrendRow
from datetime import datetime, timedelta


def create_app():
    app = FastAPI()

    @app.get("/api/health", response_model=HealthOut)
    def health():
        return HealthOut(status="ok", time=datetime.utcnow())

    @app.get("/api/summary", response_model=SummaryOut)
    def summary():
        now = datetime.utcnow()
        kpis = [
            KpiCard(
                id="total_orders",
                label="Total Orders",
                value=1234,
                unit="orders",
                delta=12.3,
                color_token="ok",
                source="orders-db",
                freshness=now,
            ),
            KpiCard(
                id="total_revenue",
                label="Total Revenue",
                value=98765.43,
                unit="USD",
                delta=-1.2,
                color_token="warning",
                source="payments-db",
                freshness=now,
            ),
        ]

        trend = []
        for i in range(7):
            bucket = now - timedelta(days=6 - i)
            trend.append(
                TrendRow(
                    bucket_date=bucket,
                    total_orders=100 + i,
                    total_revenue=1000.0 + i * 10.0,
                    avg_order_value=10.0 + i * 0.1,
                    status_open=5 + i,
                    status_closed=95 - i,
                )
            )

        return SummaryOut(kpis=kpis, trend=trend)

    return app
