Team Standard: Fare Auto package

This package provides a locally-testable fare prediction smoke-fit, similarity
index, Q&A assistant scaffolding, gateway shim, evaluation driver, and a PDF
executive summary generator. All tests run offline and do not call external
LLM or Databricks services.

Run tests:

    python -m unittest discover -s ml/fare_auto/tests

Notes:
- No unit test will write to Unity Catalog tables. Integration writes are gated
  behind RUN_INTEGRATION and disabled by default.
- PII fields (pickup_zip, dropoff_zip) are masked in persisted artifacts.
