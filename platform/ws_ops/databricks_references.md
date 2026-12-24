# Databricks authoritative references used by workspace ops helper

These links point to the official Databricks documentation pages and API
references for the SDK features and REST APIs used by the WorkspaceOps helper.
Use these to verify exact parameter names and return fields.

- Databricks Python SDK (official guide & API reference):
  https://docs.databricks.com/dev-tools/python-sdk/latest/index.html

- Jobs API reference (latest):
  https://docs.databricks.com/dev-tools/api/latest/jobs.html
  - Relevant operations: runs/submit (or jobs/run-now), runs/get, runs/get-output
  - Common fields: run_id (or runId), state.result_state, state.life_cycle_state

- SQL Warehouses API (Serverless / SQL endpoints):
  https://docs.databricks.com/dev-tools/api/latest/sql/warehouses.html
  - Fields indicating state: state, status, life_cycle_state (varies by SDK/version)

- Unity Catalog API index and tables endpoints:
  https://docs.databricks.com/dev-tools/api/latest/unity-catalog/index.html
  https://docs.databricks.com/dev-tools/api/latest/unity-catalog/tables.html
  - Parameters to list tables: catalog_name, schema_name (sometimes named schema_name)
  - Typical response fields: name, full_name, columns (with name, type, nullable)

- Databricks CLI and authentication guidance:
  https://docs.databricks.com/dev-tools/cli/index.html
  https://docs.databricks.com/dev-tools/cli/authentication.html
  - Use databricks auth profiles or DATABRICKS_CONFIG_PROFILE to select profile

- SDK error and exception shapes:
  Refer to the Python SDK docs above and the Jobs/SQL/Unity Catalog API pages for
  error payload shapes. The SDK exposes typed exceptions (e.g., NotFound,
  PermissionDenied) documented in the SDK reference.

Notes about parameter names and shapes used by the helper
- Listing tables: SDK often provides tables.list(catalog_name=..., schema_name=...) which
  returns iterable objects with .name or .full_name and .columns (list) where columns have
  .name, .type (or .data_type), and .nullable.
- Warehouse status: SDK warehouses.get(id=...) (or sql.warehouses.get) returns an object
  with .state or .status or .life_cycle_state depending on SDK version. Helper inspects
  these fields and maps common values (RUNNING, STOPPED, PENDING, ERROR).
- Jobs Run flow: jobs.run_now or jobs.submit returns run_id/runId. Polling via jobs.get_run
  (or jobs.get) returns a status object containing life_cycle_state and state.result_state
  (or equivalent) — helper treats runs with SUCCESS as success, FAILED/INTERNAL_ERROR as failure.

These links are authoritative and should be consulted when SDK methods behave differently
than expected or when upgrading databricks-sdk versions.
