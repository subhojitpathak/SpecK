Team Standard: Workspace ops helper README

This package provides a lightweight WorkspaceOps helper and a validation CLI to
inspect Unity Catalog metadata, check SQL Warehouse (Serverless) status, and
optionally trigger non-destructive job runs.

How to run the validator (manual)
- python -m platform.ws_ops.cli --profile <dev-profile>

Run tests
- python -m unittest discover -s tests

Dev dependencies
- pytest, databricks-sdk (for interactive usage). Tests mock the SDK and do not
  require a live workspace.
