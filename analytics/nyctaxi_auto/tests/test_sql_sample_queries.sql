-- Sample queries for manual validation (not executed in CI)
-- 1) Compare aggregated trips for a day
SELECT pickup_date, pickup_hour, distance_bucket, SUM(count_in_bucket) as total_trips, SUM(total_fare_in_bucket) as total_fare
FROM uc_robinhood_dev.testknight_test.trips_auto_summary
WHERE pickup_date = DATE '2019-01-02'
GROUP BY pickup_date, pickup_hour, distance_bucket
ORDER BY pickup_hour, distance_bucket;

-- 2) Sample detailed rows with deterministic enrichment
SELECT tpep_pickup_datetime, trip_distance, fare_amount, trip_description, ai_summary, ai_category
FROM uc_robinhood_dev.testknight_test.trips_auto_summary
WHERE pickup_date BETWEEN DATE '2019-01-01' AND DATE '2019-01-07'
LIMIT 50;
