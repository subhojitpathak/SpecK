#!/usr/bin/env bash
set -euo pipefail

SQL_FILE="analytics/nyctaxi_auto/sql/create_trips_auto_summary.sql"
METRIC_YAML="analytics/nyctaxi_auto/sql/trips_auto_metrics.metricview.yaml"
DASH_JSON="analytics/nyctaxi_auto/nyctaxi_auto_exec_dashboard.json"
QNA_JSON="analytics/nyctaxi_auto/nyctaxi_auto_qna.json"

echo "Running static checks for nyctaxi_auto..."

# Check files exist
for f in "$SQL_FILE" "$METRIC_YAML" "$DASH_JSON" "$QNA_JSON"; do
  if [[ ! -f "$f" ]]; then
    echo "ERROR: missing file $f"
    exit 2
  fi
done

echo "Checking SQL references..."
# Ensure allowed source columns are present
grep -E "tpep_pickup_datetime" -n "$SQL_FILE" || { echo "ERROR: tpep_pickup_datetime not found in SQL"; exit 3; }
grep -E "tpep_dropoff_datetime" -n "$SQL_FILE" || { echo "ERROR: tpep_dropoff_datetime not found in SQL"; exit 3; }
grep -E "trip_distance" -n "$SQL_FILE" || { echo "ERROR: trip_distance not found in SQL"; exit 3; }
grep -E "fare_amount" -n "$SQL_FILE" || { echo "ERROR: fare_amount not found in SQL"; exit 3; }

# Ensure PII columns are NOT referenced
if grep -E "pickup_zip|dropoff_zip" -n "$SQL_FILE" >/dev/null; then
  echo "ERROR: PII columns referenced in SQL"
  exit 4
fi

# Ensure target UC schema is used for writes
if ! grep -q "uc_robinhood_dev.testknight_test.trips_auto_summary" "$SQL_FILE" ; then
  echo "ERROR: target table uc_robinhood_dev.testknight_test.trips_auto_summary not found in SQL"
  exit 5
fi

# Basic YAML/JSON syntax checks
python - <<PY
import sys, yaml, json
try:
    with open('$METRIC_YAML') as f:
        yaml.safe_load(f)
except Exception as e:
    print('ERROR: metric YAML parse failed:', e)
    sys.exit(6)
try:
    with open('$DASH_JSON') as f:
        json.load(f)
    with open('$QNA_JSON') as f:
        json.load(f)
except Exception as e:
    print('ERROR: dashboard/QnA JSON parse failed:', e)
    sys.exit(7)
print('YAML/JSON parse ok')
PY

# Optional: check databricks CLI presence for schema checks
if command -v databricks >/dev/null 2>&1; then
  echo "Databricks CLI found. You may run live checks by setting --profile or DATABRICKS_CONFIG_PROFILE."
  echo "To validate catalog objects: databricks tables get samples.nyctaxi.trips --profile <profile>"
else
  echo "Databricks CLI not found; skipping live catalog checks."
fi

echo "All static checks passed."
exit 0
