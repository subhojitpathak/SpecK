-- Sample validation queries (manual run in dev warehouse)
SELECT COUNT(*) FROM uc_robinhood_dev.testknight_test.trips_summary;

SELECT COUNT(*) FROM samples.nyctaxi.trips WHERE tpep_pickup_datetime >= DATE '2019-01-01' AND tpep_pickup_datetime < DATE '2019-01-08' LIMIT 500;

SELECT total_trips, total_fare_amount, avg_trip_distance, avg_fare_per_mile FROM uc_robinhood_dev.testknight_test.trips_metrics_view_for_tests;
