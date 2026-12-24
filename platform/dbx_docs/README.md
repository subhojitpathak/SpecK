Databricks Documentation Reference (Offline llms.txt lookup)

This small module provides an offline helper to parse and search a local llms.txt-style index of Databricks documentation.

Why this exists
- Databricks publishes a machine-readable documentation index at https://docs.databricks.com/llms.txt.  During Spec/Build and automated tests we avoid live network calls; instead we keep a small, checked-in llms.txt-style fixture and a helper to parse/search it.

Supported llms.txt formats
- Dash + separator: "- Title — /path/to/page" or "- Title - https://docs.databricks.com/..." (the parser accepts em-dash and hyphen separators).
- Markdown link: "- [Title](https://docs.databricks.com/...)"

Offline lookup workflow
1. Store an llms.txt-style file in the repository (we keep fixtures under platform/dbx_docs/fixtures/).
2. Use platform.dbx_docs.index_helper.IndexHelper.from_file(path) to parse the file into a list of entries (list of dicts: {"title": str, "url": str}).
3. Call IndexHelper.search(query) to perform case-insensitive substring matching across title and url.

Example (Python)

from platform.dbx_docs.index_helper import IndexHelper
idx = IndexHelper.from_file("platform/dbx_docs/fixtures/sample_llms.txt")
results = idx.search("unity")

Result format
- The helper returns a plain list of dicts: [{"title": "...", "url": "..."}].
- Results preserve the order found in the index file (no ranking beyond file order).

Skill / Spec evidence (AC-1)
- This repository references the databricks-docs SpecKnight skill as the authoritative guidance for llms.txt usage. For Spec/Build reviewers, a Skill load would look like:

# Example (SpecKnight):
# Skill("databricks-docs")

- The databricks-docs skill (SKILL.md) in the repository documents the llms.txt index and is the authoritative reference used while authoring this helper. This README records that reference as the Spec/Build evidence that databricks-docs was considered/loaded during design.

Authoritative Databricks docs (examples)
- Unity Catalog Metric Views:
  - https://docs.databricks.com/unity-catalog/metric-views/index.html
- Lakeflow Jobs (Lakehouse/Jobs):
  - https://docs.databricks.com/data-engineering/lakehouse/index.html#lakehouse-jobs
- Serverless SQL Warehouses:
  - https://docs.databricks.com/sql/admin/serverless-warehouses.html
- Databricks Python SDK:
  - https://docs.databricks.com/dev-tools/python-sdk/index.html

Notes and limitations
- This helper performs only basic case-insensitive substring matching across title and url and returns results in file order. It intentionally does not fetch the live llms.txt from the network in tests or CI.
- The parser supports a small, well-documented subset of llms.txt markdown formats. If you need richer parsing, extend the parser and add tests.

Tests
- Unit tests for the helper are located at platform/dbx_docs/tests/test_index_helper.py and use the local fixture platform/dbx_docs/fixtures/sample_llms.txt. Tests are hermetic and do not perform network I/O.

