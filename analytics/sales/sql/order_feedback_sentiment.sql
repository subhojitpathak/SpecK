-- Author: analytics-team@example.com
-- Purpose: Create a persisted sentiment & summary artifact main.sales.order_feedback_sentiment
-- Created: 2026-12-22
-- Notes: This SQL uses ai_classify and ai_summarize. These functions incur LLM cost; persist outputs to avoid re-invocation.

-- Preferred: CREATE MATERIALIZED VIEW (if supported)
-- Fallback: CREATE OR REPLACE TABLE AS SELECT (persist results)

-- MATERIALIZED VIEW variant (commented out for environments that do not support it):
-- CREATE OR REPLACE MATERIALIZED VIEW main.sales.order_feedback_sentiment
-- COMMENT 'Materialized sentiment & summary of order feedback. AI provenance included in ai_provenance column.'
-- SCHEDULE EVERY 1 HOUR
-- AS
-- SELECT
--   of.order_id,
--   of.feedback_id,
--   ai_classify(of.comment, ARRAY('positive','neutral','negative')):response[0]::STRING AS sentiment_label,
--   ai_summarize(of.comment, 25) AS summary,
--   CONCAT('ai_classify:v1|ai_summarize:v1|created_at=', current_timestamp()) AS ai_provenance
-- FROM main.sales.order_feedback of
-- WHERE of.comment IS NOT NULL;

-- Fallback persisted-table variant (safe to run in any workspace; materializes AI outputs):
CREATE OR REPLACE TABLE main.sales.order_feedback_sentiment AS
SELECT
  of.order_id,
  of.feedback_id,
  -- ai_classify returns a VARIANT; access response[0] as STRING in SQL
  ai_classify(of.comment, ARRAY('positive','neutral','negative')):response[0]::STRING AS sentiment_label,
  ai_summarize(of.comment, 25) AS summary,
  CONCAT('ai_classify:v1|ai_summarize:v1|created_at=', current_timestamp()) AS ai_provenance
FROM main.sales.order_feedback of
WHERE of.comment IS NOT NULL;

-- Provenance: records which AI functions were used and a timestamp. Persisted outputs reduce cost and avoid re-calling LLMs on every dashboard read.

-- Suggested: schedule this SQL to run hourly/daily via a job to keep sentiment up-to-date. Consider batching and sampling to control cost on large tables.
