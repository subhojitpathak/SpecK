-- Author: analytics-team@example.com
-- Purpose: Create governed schema main.sales for sales analytics artifacts
-- Created: 2026-12-22

CREATE SCHEMA IF NOT EXISTS main.sales
COMMENT 'Governed sales schema for KPI and sentiment assets. Owner: data_engineering'
;

-- Governance tags (example):
-- TAGS: sensitivity=internal, domain=sales

-- Example grants (illustrative only):
-- GRANT USE CATALOG ON CATALOG main TO `data_readers`;
-- GRANT USE SCHEMA ON SCHEMA main.sales TO `data_readers`;
-- GRANT SELECT ON SCHEMA main.sales TO `analytics_team`;

-- Note: Replace the example principals with approved governance groups before applying.
