NYC Taxi Live analytics demo

This small package builds a demo analytics surface from samples.nyctaxi.trips and
materializes artifacts under uc_robinhood_dev.testknight_test only.

Key artifacts
- Delta table: uc_robinhood_dev.testknight_test.trips_summary (demo subset, AI enrichments)
- Metric view: uc_robinhood_dev.testknight_test.trips_metrics (total_trips, total_fare_amount, avg_trip_distance, avg_fare_per_mile)
- Lakeview dashboard JSON: nyctaxi_live.lvdash.json (references the UC assets)
- Genie space payload: genie_space.json (references UC assets)
- databricks.yml (root bundle) declares a deploy job to create the table and metric view

PII handling
- pickup_zip and dropoff_zip are PII and are NOT written to any artifact in this package.
- trip_description is engineered to be non-PII: time, distance, and fare only.

How to run (developer)
1. Run local static tests:
   python -m unittest discover -s analytics/nyctaxi_live/tests

2. Prepare databricks.yml dev target: the dev target is preconfigured with the Serverless Starter Warehouse id (ee1abbe5e98cb5e7). To use a different warehouse, override via bundle CLI (--var warehouse_id=<id>) or modify targets.dev.variables.warehouse_id locally.

3. Deploy bundle to create the job resource:
   databricks bundle deploy --target dev --profile <profile>

4. Run the deploy job to create the table and metric view (this executes SQL on the warehouse):
   databricks bundle run deploy_nyctaxi_live --target dev --profile <profile>

5. Validate artifacts (manual):
   - Inspect table: SELECT * FROM uc_robinhood_dev.testknight_test.trips_summary LIMIT 10
   - Ensure pickup_zip / dropoff_zip are absent
   - Validate measures against direct queries on samples.nyctaxi.trips using the same deterministic filter

Notes
- All SQL and JSON artifacts in this repo are static and only reference samples.nyctaxi.trips (read-only) and
  uc_robinhood_dev.testknight_test (write). No other schemas are written.
- AI functions (ai_summarize, ai_classify) are used only on a small deterministic subset to control cost. Results are materialized.
- Tags and comments: table/column comments are added in SQL; UC tags can be applied post-deploy by governance owners. See CHANGELOG.md for author/date.
