-- Create a simple view to expose the four governed metrics for testing
CREATE OR REPLACE VIEW uc_robinhood_dev.testknight_test.trips_auto_metrics_view_for_tests AS
SELECT
  COUNT(1) AS total_trips,
  SUM(fare_amount) AS total_revenue,
  AVG(trip_distance) AS avg_trip_distance,
  CASE WHEN SUM(trip_distance) = 0 THEN NULL ELSE SUM(fare_amount) / NULLIF(SUM(trip_distance),0) END AS avg_fare_per_mile
FROM uc_robinhood_dev.testknight_test.trips_auto_summary;

-- Note: trips_auto_metrics.metricview.yaml is the authoritative metric definition for governance
