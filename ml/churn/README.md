Churn ML package

This package contains training, serving, and Vector Search configuration for a customer churn model.

Run unit tests:

python -m unittest discover -s ml/churn/tests

PII handling:
- Emails are hashed via SHA256 before being written to artifacts or indexes.
- Serving payload logging defaults to redact_pii: true.

See contract file at ml/churn/contract/ai_demo_churn_predictions_contract.md
