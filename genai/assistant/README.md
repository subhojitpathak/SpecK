GenAI Assistant scaffolding

This directory contains local, offline-first scaffolding for a RAG Knowledge Assistant, Unity Gateway routing config, MLflow evaluation helpers and a deterministic PDF report generator used for unit tests and developer previews.

Notes:
- The Agent Bricks spec references the Unity Catalog table `uc_robinhood_dev.testknight_test.trips_summary` as a documented example only. That table omits zip codes (PII suppressed) and is used for documentation; tests do not access Unity Catalog or any external resources.
- Tests do not require real secrets or network access. MLflow-based tests log to a local file-based tracking URI.

Files added:
- agent_bricks_spec.yaml - Example Knowledge Assistant / Supervisor Agent scaffold (human-reviewable)
- gateway_config.yaml - Example Unity Gateway routing config (rate_limit, fallback, telemetry placeholders)
- scorer_config.yaml - Scorer definitions for local MLflow evaluation
- validators.py - Local YAML validators for the above configs
- mlflow_eval.py - Local evaluation driver with mlflow fallback
- scorers.py - Deterministic groundedness/correctness scorers
- pdf_generator.py - Deterministic minimal PDF writer used in tests
- fixtures/ - Small synthetic fixtures used by tests (no PII)
- tests/ - Unittest-based tests validating configs, evaluation and PDF output
