NYC Taxi Auto Analytics Pack

Overview
--------
This package provides a lightweight executive analytics pack for NYC Taxi data.
It reads only from samples.nyctaxi.trips (read-only) and writes all artifacts into
uc_robinhood_dev.testknight_test. It includes:

- SQL to create uc_robinhood_dev.testknight_test.trips_auto_summary (deterministic enrichments and aggregations)
- Metric view YAML and an apply SQL to create a test view for KPIs
- Dashboard JSON (repo-only) with 4 KPI tiles and a trend chart
- Q&A configuration JSON with sample business questions
- Local check scripts and tests so new engineers can validate artifacts

Security & Privacy
------------------
- pickup_zip and dropoff_zip (PII) are NOT used anywhere.
- The table comment in the SQL includes a privacy note. UC tags/labels should be applied by governance owners post-deploy.

Local validation
----------------
1. Run unit tests (static checks):
   python -m unittest discover -s analytics/nyctaxi_auto/tests

2. Run the lightweight static check script:
   chmod +x analytics/nyctaxi_auto/check_local.sh
   ./analytics/nyctaxi_auto/check_local.sh

3. Optional richer checks using the Databricks CLI or Python SDK (requires credentials):
   See check_local.py header for usage. The script will attempt to discover the source table schema and report missing columns if CLI/SKD configured.

Deploy (human step)
-------------------
This repo does NOT auto-deploy artifacts. To deploy the SQL against a warehouse, run a bundle or execute the SQL manually using your Databricks CLI:

Example (human-run):
- databricks bundle deploy --target dev --profile <profile>
- databricks bundle run deploy_trips_auto_sql --target dev --profile <profile>

Or run the SQL directly (ad-hoc):
- databricks experimental aitools tools query --warehouse ee1abbe5e98cb5e7 --profile <profile> "$(cat analytics/nyctaxi_auto/sql/create_trips_auto_summary.sql)"

After deploy
-----------
- The object uc_robinhood_dev.testknight_test.trips_auto_summary will be created/updated. Governance owners should apply UC tags and labels (owner, purpose, pii:false_for_zips).
- Run the apply SQL to create uc_robinhood_dev.testknight_test.trips_auto_metrics_view_for_tests for quick validation.

Notes
-----
- All artifacts are additive and use _auto suffixes to avoid collision with existing objects.
- The enrichment fields ai_summary and ai_category are deterministic SQL CASE expressions (no external AI calls) and thus auditable.

Support
-------
For questions about deployment or governance tags, contact the data platform team.
