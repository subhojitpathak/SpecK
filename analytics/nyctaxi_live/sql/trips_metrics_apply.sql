-- Apply metric view: create or replace using a simple CREATE VIEW wrapper that references the metric YAML
-- Databricks DABs don't have native metric-view resource; this SQL is a placeholder to run as part of the job.
-- The actual creation of metric views may be performed via the CLI or UI; this script creates a simple view for testing parity.

CREATE OR REPLACE VIEW uc_robinhood_dev.testknight_test.trips_metrics_view_for_tests AS
SELECT
  COUNT(1) AS total_trips,
  SUM(fare_amount) AS total_fare_amount,
  AVG(trip_distance) AS avg_trip_distance,
  CASE WHEN SUM(trip_distance) = 0 THEN NULL ELSE SUM(fare_amount) / SUM(trip_distance) END AS avg_fare_per_mile
FROM uc_robinhood_dev.testknight_test.trips_summary;

-- Note: the canonical metric view YAML is in trips_metrics.metricview.yaml
