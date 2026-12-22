# Local setup for Sales Analytics feature

This document explains how to prepare your environment to run the unit tests for
analytics/sales locally in fixture/mock mode.

Prerequisites
- Python 3.8+ with virtualenv or venv
- pytest or python -m unittest discovery
- (Optional) databricks CLI if you want to validate your profile; tests do NOT call Databricks when running in local mode.

Quick steps
1. Create and activate a venv:
   python -m venv .venv
   source .venv/bin/activate
   pip install -U pip
   pip install -r requirements.txt  # if present

2. Run the local check script:
   bash analytics/sales/scripts/local_check.sh

Important notes
- Tests run in a local/mock mode. Set SALES_TEST_MODE=local to force tests to use fixtures and mocked AI functions.
- An example databricks.yml is provided as analytics/sales/databricks.yml.example. It is only illustrative and must be populated with real values by an operator prior to deployment.
- AI function usage is materialized in the sentiment SQL; ai_classify/ai_summarize calls are billed when executed in a real workspace. The SQL includes a fallback path for environments without CREATE MATERIALIZED VIEW support.

Databricks CLI profile check
- If you have the databricks CLI installed and want to check a profile, set PROFILE environment variable and run the local_check.sh script. The script will warn if PROFILE is absent.

Running tests
SALES_TEST_MODE=local python -m unittest discover -s tests

Contact
- Author: analytics-team@example.com
- Feature: DS-4
