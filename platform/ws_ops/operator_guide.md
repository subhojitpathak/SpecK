# Operator Guide: Workspace validation and safe bundle workflow

This concise guide explains how operators and engineers can use the included
validation script (platform/ws_ops/cli.py) to check Databricks CLI profiles,
workspace connectivity, Unity Catalog table metadata, SQL Warehouse status, and
optionally trigger a non-destructive job run.

Key files:
- platform/ws_ops/cli.py - validation script (python -m platform.ws_ops.cli)
- platform/ws_ops/operator_guide.md - this guide
- platform/ws_ops/databricks_references.md - authoritative Databricks docs

Prerequisites
- Databricks CLI and Python environment with databricks-sdk installed for
  interactive use. For tests, the SDK is mocked.
- A configured Databricks CLI profile in ~/.databrickscfg or set DATABRICKS_CONFIG_PROFILE
  environment variable.

Common checks (quick)
1. List configured CLI profiles:
   - databricks auth profiles
2. Set profile for a command:
   - databricks auth login --profile my-profile
   - or export DATABRICKS_CONFIG_PROFILE=my-profile

Run the validation script (dry-run)
- Basic:
  python -m platform.ws_ops.cli --profile dev

- Check specific catalog/schema/table and warehouse:
  python -m platform.ws_ops.cli --profile dev --catalog uc_robinhood_dev --schema testknight_test --table trips_summary --warehouse-id ee1abbe5e98cb5e7

- Capture logs for triage (redact tokens before sharing):
  python -m platform.ws_ops.cli --profile dev --log-output /tmp/ws_ops_log

Job submission
- The script will only submit a job when --job-id is provided and the user
  confirms at the prompt, unless --yes is passed to skip confirmation.
- Do NOT include production job ids in code. Always verify a job's tasks are
  non-destructive before running it from this script.

Safe bundle validate/deploy workflow
- Recommended targets: dev, staging only.
- Example validate and deploy commands (with explicit profile):
  - databricks bundle validate --profile dev
  - databricks bundle deploy -t dev --profile dev
- Warning: Never run bundle deploy against production without explicit
  manager approval. To deploy to production, use --allow-prod in this script as
  an explicit acknowledgement and follow change approval procedures.

Exit codes
- 0: success
- 2: authentication/profile error
- 3: connectivity or transient API error
- 4: workspace unrecoverable state (warehouse error)
- 5: job submission or job runtime error/timeouts

Logging and audit
- Use --log-output to write raw payloads for incident triage. DO NOT include
  PATs or tokens in logs sent to third parties. Redact credentials before sharing.

Developer notes
- Tests are offline and mock the databricks SDK. To run tests locally:
  1. Create a virtualenv: python -m venv .venv && source .venv/bin/activate
  2. pip install pytest databricks-sdk
  3. python -m unittest discover -s tests

Contact
- Platform engineering: platform-team@example.com
