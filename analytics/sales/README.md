# Sales Analytics Feature

This directory contains a self-contained sales analytics feature intended to be
unit-testable locally with fixture data. It includes Unity Catalog DDL, Databricks
SQL for AI-enrichment (sentiment), a governed metric view YAML, a Lakeview
dashboard JSON, a Genie curated space JSON, local onboarding documentation and
a local check script.

Artifacts:
- ddl/: Unity Catalog DDL for main.sales schema and tables (orders, order_feedback)
- sql/: sentiment materialization SQL (order_feedback_sentiment)
- metric_views/: sales_metrics.metric_view.yaml (governed measures)
- dashboards/: Lakeview dashboard JSON (sales_overview.lvdash.json)
- genie/: Genie serialized space (sales_genie_space.json)
- scripts/: local_check.sh to validate local dev readiness
- tests/fixtures/: CSV fixtures used by the unit tests
- tests/: unit test that validates artifacts parse and runs a mocked sentiment transform

Run tests (local/mock mode):

SALES_TEST_MODE=local python -m unittest discover -s tests

See analytics/sales/local_setup.md for local developer setup steps and guidance.
