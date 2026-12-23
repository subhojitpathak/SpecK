-- Idempotent SQL to create uc_robinhood_dev.testknight_test.trips_auto_summary
-- Reads only from samples.nyctaxi.trips (allowed columns: tpep_pickup_datetime, tpep_dropoff_datetime, trip_distance, fare_amount)
-- WARNING: PII fields (zip codes) are intentionally NOT used.

BEGIN
  -- Create a safe staging table with a deterministic demo subset and aggregated rows
  CREATE OR REPLACE TABLE uc_robinhood_dev.testknight_test.trips_auto_summary__staging
  USING DELTA AS
  SELECT
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    trip_distance,
    fare_amount,
    -- derived duration in minutes (decimal)
    CAST((unix_timestamp(tpep_dropoff_datetime) - unix_timestamp(tpep_pickup_datetime)) / 60.0 AS DECIMAL(27,6)) AS trip_duration_minutes,
    DATE(tpep_pickup_datetime) AS pickup_date,
    HOUR(tpep_pickup_datetime) AS pickup_hour,
    -- distance bucket boundaries: 0-1, 1-5, 5-15, >15
    CASE
      WHEN trip_distance IS NULL THEN 'unknown'
      WHEN trip_distance < 1 THEN '0-1'
      WHEN trip_distance < 5 THEN '1-5'
      WHEN trip_distance < 15 THEN '5-15'
      ELSE '>15'
    END AS distance_bucket,
    -- deterministic non-PII human-friendly description
    concat('Pickup ', date_format(tpep_pickup_datetime, 'yyyy-MM-dd HH:mm'), ', ', round(trip_distance,1), 'mi, $', round(fare_amount,2)) AS trip_description,
    -- Deterministic "AI-like" summary (no external calls): short, rule-based
    CASE
      WHEN trip_distance IS NULL AND fare_amount IS NULL THEN 'No distance or fare available.'
      WHEN trip_distance < 1 THEN 'Short ride; typically intra-neighborhood.'
      WHEN trip_distance >= 15 THEN 'Long ride; candidate for airport or long-distance trip.'
      WHEN pickup_hour BETWEEN 7 AND 9 OR pickup_hour BETWEEN 16 AND 19 THEN 'Likely a commute-time trip.'
      ELSE 'Standard trip.'
    END AS ai_summary,
    -- Deterministic category assignment
    CASE
      WHEN trip_distance IS NULL THEN 'other'
      WHEN trip_distance < 1 THEN 'short-ride'
      WHEN trip_distance >= 15 THEN 'airport'
      WHEN pickup_hour BETWEEN 7 AND 9 OR pickup_hour BETWEEN 16 AND 19 THEN 'commute'
      ELSE 'other'
    END AS ai_category,
    -- provenance: hash of pickup + distance + fare
    sha2(concat(coalesce(cast(tpep_pickup_datetime as string), ''), '|', coalesce(cast(trip_distance as string), ''), '|', coalesce(cast(fare_amount as string), '')), 256) AS source_row_id,
    current_timestamp() AS ingest_timestamp,
    -- Aggregation placeholders (null for detailed rows)
    CAST(NULL AS BIGINT) AS count_in_bucket,
    CAST(NULL AS DOUBLE) AS total_fare_in_bucket
  FROM samples.nyctaxi.trips
  WHERE tpep_pickup_datetime >= DATE '2019-01-01' AND tpep_pickup_datetime < DATE '2019-01-08'
  LIMIT 200;

  -- Aggregated rows by date/hour/distance bucket
  CREATE OR REPLACE TEMP VIEW __nyctaxi_auto_agg AS
  SELECT
    DATE(tpep_pickup_datetime) AS pickup_date,
    HOUR(tpep_pickup_datetime) AS pickup_hour,
    CASE
      WHEN trip_distance IS NULL THEN 'unknown'
      WHEN trip_distance < 1 THEN '0-1'
      WHEN trip_distance < 5 THEN '1-5'
      WHEN trip_distance < 15 THEN '5-15'
      ELSE '>15'
    END AS distance_bucket,
    NULL AS tpep_pickup_datetime,
    NULL AS tpep_dropoff_datetime,
    NULL AS trip_distance,
    NULL AS fare_amount,
    NULL AS trip_duration_minutes,
    NULL AS trip_description,
    NULL AS ai_summary,
    NULL AS ai_category,
    sha2(concat('agg', '|', coalesce(cast(DATE(tpep_pickup_datetime) as string), ''), '|', coalesce(cast(HOUR(tpep_pickup_datetime) as string), ''), '|', CASE
      WHEN trip_distance IS NULL THEN 'unknown'
      WHEN trip_distance < 1 THEN '0-1'
      WHEN trip_distance < 5 THEN '1-5'
      WHEN trip_distance < 15 THEN '5-15'
      ELSE '>15'
    END), 256) AS source_row_id,
    current_timestamp() AS ingest_timestamp,
    COUNT(1) AS count_in_bucket,
    SUM(fare_amount) AS total_fare_in_bucket
  FROM samples.nyctaxi.trips
  GROUP BY DATE(tpep_pickup_datetime), HOUR(tpep_pickup_datetime),
    CASE
      WHEN trip_distance IS NULL THEN 'unknown'
      WHEN trip_distance < 1 THEN '0-1'
      WHEN trip_distance < 5 THEN '1-5'
      WHEN trip_distance < 15 THEN '5-15'
      ELSE '>15'
    END
  ORDER BY pickup_date, pickup_hour, distance_bucket
  LIMIT 1000;

  -- Combine detailed staging rows with aggregated rows into final staging
  CREATE OR REPLACE TABLE uc_robinhood_dev.testknight_test.trips_auto_summary__combined_staging
  USING DELTA AS
  SELECT * FROM uc_robinhood_dev.testknight_test.trips_auto_summary__staging
  UNION ALL
  SELECT
    tpep_pickup_datetime,
    tpep_dropoff_datetime,
    trip_distance,
    fare_amount,
    trip_duration_minutes,
    pickup_date,
    pickup_hour,
    distance_bucket,
    trip_description,
    ai_summary,
    ai_category,
    source_row_id,
    ingest_timestamp,
    count_in_bucket,
    total_fare_in_bucket
  FROM __nyctaxi_auto_agg;

  -- Atomic swap to final table in target UC schema only
  CREATE OR REPLACE TABLE uc_robinhood_dev.testknight_test.trips_auto_summary
  USING DELTA AS
  SELECT * FROM uc_robinhood_dev.testknight_test.trips_auto_summary__combined_staging;

  -- Comments (table and key columns) and governance/privacy note
  COMMENT ON TABLE uc_robinhood_dev.testknight_test.trips_auto_summary IS 'NYC Taxi auto summary table (demo subset & aggregations) built from samples.nyctaxi.trips; PII suppressed (zip codes omitted). Owner: <data_owner_email@example.com>. Governance: apply UC tags/labels post-deploy.';

  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.tpep_pickup_datetime IS 'Pickup timestamp from source samples.nyctaxi.trips';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.tpep_dropoff_datetime IS 'Dropoff timestamp from source samples.nyctaxi.trips';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.trip_distance IS 'Trip distance in miles from source';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.fare_amount IS 'Fare amount in USD from source';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.trip_duration_minutes IS 'Computed trip duration in minutes';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.trip_description IS 'Deterministic non-PII description: pickup datetime, rounded distance and fare';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.ai_summary IS 'Deterministic human-friendly summary generated by SQL rules (no external AI calls)';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.ai_category IS 'Deterministic category (commute, airport, short-ride, other) assigned by SQL rules';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.source_row_id IS 'Provenance hash for traceability';
  COMMENT ON COLUMN uc_robinhood_dev.testknight_test.trips_auto_summary.ingest_timestamp IS 'Record ingest timestamp (materialization time)';

  -- Governance note: UC tags/labels should be applied by data governance team after deploy. e.g., owner, purpose, pii:false_for_zips
END
