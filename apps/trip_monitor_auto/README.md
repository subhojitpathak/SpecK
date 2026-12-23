Team Standard: README for trip_monitor_auto

Local run (mock backend):

export USE_MOCK_BACKEND=true
export DATABRICKS_APP_PORT=8000
uvicorn apps.trip_monitor_auto.app:app --host 0.0.0.0 --port 8000

Run tests:

python -m unittest discover -s apps/trip_monitor_auto/tests

Schema DDL:

See apps/trip_monitor_auto/schema.sql

Deployment:

Edit apps/trip_monitor_auto/manifest.yml resource placeholders for your Lakebase postgres branch and database and the warehouse id. Use valueFrom placeholders for CI-managed secrets when deploying.
