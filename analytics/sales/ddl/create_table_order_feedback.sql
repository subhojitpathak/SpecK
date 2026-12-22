-- Author: analytics-team@example.com
-- Purpose: Create table main.sales.order_feedback (managed Delta) for free-text feedback
-- Created: 2026-12-22

CREATE TABLE IF NOT EXISTS main.sales.order_feedback (
  order_id BIGINT NOT NULL COMMENT 'FK to main.sales.orders.order_id',
  feedback_id BIGINT COMMENT 'Surrogate feedback id; consider GENERATED ALWAYS AS IDENTITY in production',
  comment STRING COMMENT 'Free-text feedback. May contain PII; consider ai_mask before storing or before presenting in dashboards.',
  rating INT COMMENT 'Optional numeric rating (1-5)',
  created_at TIMESTAMP COMMENT 'When the feedback was created'
)
COMMENT 'Per-order feedback for sentiment analysis and customer insights. Author: analytics-team@example.com'
;

-- Example tags and grants:
-- ALTER TABLE main.sales.order_feedback SET TBLPROPERTIES ('tags.owner'='analytics-team');
-- GRANT SELECT ON TABLE main.sales.order_feedback TO `data_readers`;
-- GRANT SELECT ON TABLE main.sales.order_feedback TO `analytics_team`;

-- Note: This DDL is a template. Use governance-approved principals for GRANT statements in production.
