-- Create a staging table with a small deterministic subset and materialize AI enrichments
-- Writes only to uc_robinhood_dev.testknight_test.trips_summary (Delta)

BEGIN
  -- Staging table (safe, idempotent)
  CREATE OR REPLACE TABLE uc_robinhood_dev.testknight_test.trips_summary__staging
  USING DELTA AS
  SELECT
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    trip_distance,
    fare_amount,
    -- derived duration in minutes
    (unix_timestamp(tpep_dropoff_datetime) - unix_timestamp(tpep_pickup_datetime)) / 60.0 AS trip_duration_minutes,
    -- non-PII description: time, distance, fare
    concat('Pickup at ', date_format(tpep_pickup_datetime, 'HH:mm'), ', distance ', round(trip_distance,2), ' miles, fare $', round(fare_amount,2)) AS trip_description,
    -- ai functions applied on the description for a small sample; guard nulls
    CASE WHEN concat('Pickup at ', date_format(tpep_pickup_datetime, 'HH:mm'), ', distance ', round(trip_distance,2), ' miles, fare $', round(fare_amount,2)) IS NOT NULL
      THEN ai_summarize(concat('Pickup at ', date_format(tpep_pickup_datetime, 'HH:mm'), ', distance ', round(trip_distance,2), ' miles, fare $', round(fare_amount,2)), 30)
    ELSE NULL END AS ai_summary,
    CASE WHEN concat('Pickup at ', date_format(tpep_pickup_datetime, 'HH:mm'), ', distance ', round(trip_distance,2), ' miles, fare $', round(fare_amount,2)) IS NOT NULL
      THEN ai_classify(concat('Pickup at ', date_format(tpep_pickup_datetime, 'HH:mm'), ', distance ', round(trip_distance,2), ' miles, fare $', round(fare_amount,2)), array('commute','short-ride','airport','other')):response[0]::STRING
    ELSE NULL END AS ai_category,
    -- source_row_id for traceability (hash of pickup timestamp + distance + fare)
    sha2(concat(coalesce(cast(tpep_pickup_datetime as string), ''), '|', coalesce(cast(trip_distance as string), ''), '|', coalesce(cast(fare_amount as string), '')), 256) AS source_row_id,
    current_timestamp() AS ingest_timestamp
  FROM samples.nyctaxi.trips
  -- deterministic small subset: first week of 2019
  WHERE tpep_pickup_datetime >= DATE '2019-01-01' AND tpep_pickup_datetime < DATE '2019-01-08'
  LIMIT 500;

  -- Atomic swap to final table
  CREATE OR REPLACE TABLE uc_robinhood_dev.testknight_test.trips_summary
  USING DELTA AS
  SELECT * FROM uc_robinhood_dev.testknight_test.trips_summary__staging;

  -- Comments (table and key columns)
  COMMENT ON TABLE uc_robinhood_dev.testknight_test.trips_summary IS 'NYC Taxi summary table (demo subset) built from samples.nyctaxi.trips; PII suppressed (zip codes omitted)';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_summary.tpep_pickup_datetime IS 'Pickup timestamp from source';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_summary.trip_description IS 'Non-PII human-readable description: pickup time, distance, fare';

END
