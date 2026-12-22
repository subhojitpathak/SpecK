-- Author: analytics-team@example.com
-- Purpose: Create table main.sales.orders (managed Delta)
-- Created: 2026-12-22

CREATE TABLE IF NOT EXISTS main.sales.orders (
  order_id BIGINT NOT NULL COMMENT 'Maps to o_orderkey from samples.tpch* orders',
  customer_id BIGINT COMMENT 'Maps to o_custkey',
  order_status STRING COMMENT 'Maps to o_orderstatus',
  total_price DECIMAL(18,2) COMMENT 'Maps to o_totalprice; currency in USD',
  order_date DATE COMMENT 'Maps to o_orderdate',
  order_priority STRING COMMENT 'Maps to o_orderpriority',
  clerk STRING COMMENT 'Maps to o_clerk',
  ship_priority INT COMMENT 'Maps to o_shippriority',
  order_comment STRING COMMENT 'Maps to o_comment; free-text may contain PII. Consider ai_mask before sharing.'
)
COMMENT 'Orders table for sales analytics. Author: analytics-team@example.com'
;

-- Example tags and grants:
-- ALTER TABLE main.sales.orders SET TBLPROPERTIES ('tags.owner'='analytics-team');
-- GRANT SELECT ON TABLE main.sales.orders TO `data_readers`;
-- GRANT SELECT ON TABLE main.sales.orders TO `analytics_team`;

-- Note: This DDL is intended as a template. Replace grants/tags with governance-approved principals.
