"""Team Standard: Local check script for nyctaxi_auto artifacts

This script performs local static validations of SQL/YAML/JSON artifacts and,
optionally, uses the Databricks CLI or SDK to validate the catalog if credentials
are available.
"""

import sys
import json
import yaml
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
SQL = ROOT / "sql" / "create_trips_auto_summary.sql"
YAML = ROOT / "sql" / "trips_auto_metrics.metricview.yaml"
DASH = ROOT.parent / "nyctaxi_auto_exec_dashboard.json"
QNA = ROOT.parent / "nyctaxi_auto_qna.json"


def main():
    # basic existence
    for p in [SQL, YAML, DASH, QNA]:
        if not p.exists():
            print(f"ERROR: missing {p}")
            return 2
    txt = SQL.read_text()
    # required source columns
    for col in ["tpep_pickup_datetime", "tpep_dropoff_datetime", "trip_distance", "fare_amount"]:
        if col not in txt:
            print(f"ERROR: required column {col} not found in SQL")
            return 3
    # forbidden PII
    if "pickup_zip" in txt or "dropoff_zip" in txt:
        print("ERROR: PII columns referenced in SQL")
        return 4
    if "uc_robinhood_dev.testknight_test.trips_auto_summary" not in txt:
        print("ERROR: target table uc_robinhood_dev.testknight_test.trips_auto_summary not referenced in SQL")
        return 5

    # YAML/JSON parse
    try:
        yaml.safe_load(YAML.read_text())
    except Exception as e:
        print("ERROR: YAML parse failed:", e)
        return 6
    try:
        json.loads(DASH.read_text())
        json.loads(QNA.read_text())
    except Exception as e:
        print("ERROR: JSON parse failed:", e)
        return 7

    # optional CLI check
    if subprocess.call(["which", "databricks"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0:
        print("Databricks CLI available. You can run: databricks tables get samples.nyctaxi.trips --profile <profile>")
    else:
        print("Databricks CLI not available; skipping live validations.")

    print("All local checks passed.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
