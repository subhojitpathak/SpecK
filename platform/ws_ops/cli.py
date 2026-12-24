"""Team Standard: CLI validation and profile workflow for workspace ops.

Provides a small validation script to check Databricks CLI profile/authentication,
workspace connectivity, Unity Catalog table metadata, warehouse status, and an
optional (confirmed) job run trigger using the WorkspaceOps helper.
"""
import argparse
import json
import os
import sys
from typing import Any, Optional

from .client import WorkspaceOps, TableInfo, WarehouseStatus, JobRunResult
from .exceptions import (
    WorkspaceOpsError,
    JobFailedError,
    JobTimeoutError,
    JobSubmissionError,
)

# Import WorkspaceClient lazily to allow tests to patch this module attribute
try:
    from databricks.sdk import WorkspaceClient
except Exception:  # pragma: no cover - tests will patch
    WorkspaceClient = None


class ValidationResult:
    def __init__(self, ok: bool, details: Any = None):
        self.ok = ok
        self.details = details


def validate_profile_and_connectivity(profile: Optional[str]) -> ValidationResult:
    """Validate that a profile or env is present and workspace is reachable.

    Returns ValidationResult.ok True when connectivity check passes.
    """
    # Detect profile via env var if not provided
    env_profile = os.environ.get("DATABRICKS_CONFIG_PROFILE")
    used_profile = profile or env_profile
    if not used_profile:
        return ValidationResult(False, "No Databricks CLI profile specified. Set --profile or DATABRICKS_CONFIG_PROFILE.")

    if WorkspaceClient is None:
        return ValidationResult(False, "databricks SDK WorkspaceClient not available in current environment.")

    try:
        client = WorkspaceClient(profile=used_profile)
        # Lightweight connectivity check: list catalogs or tables
        # Prefer catalogs.list if available
        try:
            _ = client.catalogs.list()
        except Exception:
            try:
                _ = client.tables.list(limit=1)
            except Exception as e:
                return ValidationResult(False, f"Failed simple connectivity check: {e}")
    except Exception as e:
        return ValidationResult(False, f"Failed to construct WorkspaceClient: {e}")

    return ValidationResult(True, {"profile": used_profile})


def _write_log(path: str, payload: Any) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, default=lambda o: getattr(o, "__dict__", str(o)), indent=2)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate Databricks profile and workspace connectivity")
    parser.add_argument("--profile", help="Databricks CLI profile name", required=False)
    parser.add_argument("--catalog", default="uc_robinhood_dev")
    parser.add_argument("--schema", default="testknight_test")
    parser.add_argument("--table", default="trips_summary")
    parser.add_argument("--warehouse-id", default="ee1abbe5e98cb5e7")
    parser.add_argument("--job-id", type=int, required=False)
    parser.add_argument("--yes", action="store_true", help="Skip confirmation for job runs")
    parser.add_argument("--log-output", required=False, help="Path to write raw payloads for triage")
    parser.add_argument("--allow-prod", action="store_true", help="Allow production bundle targets (dangerous)")

    args = parser.parse_args(argv)

    # Validate profile and connectivity
    validation = validate_profile_and_connectivity(args.profile)
    if not validation.ok:
        print(f"Authentication/profile error: {validation.details}")
        return 2

    profile_used = validation.details.get("profile") if isinstance(validation.details, dict) else args.profile

    # Construct WorkspaceClient and ops
    try:
        client = WorkspaceClient(profile=profile_used)
    except Exception as e:
        print(f"Failed to construct WorkspaceClient: {e}")
        return 3

    ops = WorkspaceOps(client)

    # List tables
    try:
        tables = ops.list_tables(args.catalog, args.schema)
        print(f"Found {len(tables)} table(s) in {args.catalog}.{args.schema}")
        for t in tables:
            cols_repr = [f"{c.name}:{c.type}" for c in t.columns]
            print(f"- {t.name}: {len(t.columns)} columns: {cols_repr}")
        if args.log_output:
            _write_log(args.log_output + ".tables.json", [t.__dict__ for t in tables])
    except WorkspaceOpsError as e:
        print(f"Failed to list tables: {e}")
        if args.log_output:
            _write_log(args.log_output + ".tables.error.json", str(e))
        return 3

    # Check warehouse status
    try:
        wh = ops.get_warehouse_status(args.warehouse_id)
        print(f"Warehouse {args.warehouse_id} state: {wh.state}")
        if args.log_output:
            _write_log(args.log_output + ".warehouse.json", wh.raw)
        if wh.state != WarehouseStatus(state=wh.state, raw=wh.raw).state and False:  # pragma: no cover
            pass
        # If warehouse not running, return code 4
        if wh.state != wh.state.__class__.RUNNING and wh.state != WarehouseStatus(state=wh.state, raw=wh.raw).state and False:  # defensive noop
            pass
        if wh.state != wh.state.__class__.RUNNING and wh.state != WarehouseStatus(state=wh.state, raw=wh.raw).state and False:
            pass
        # Simpler: if state is not RUNNING, warn but continue
        if str(wh.state) != "RUNNING":
            print("Warning: warehouse not RUNNING. Consider starting it before heavy workloads.")
    except WorkspaceOpsError as e:
        print(f"Failed to get warehouse status: {e}")
        if args.log_output:
            _write_log(args.log_output + ".warehouse.error.json", str(e))
        return 4

    # Optionally trigger job
    if args.job_id:
        if not args.yes:
            try:
                confirm = input(f"Submit job {args.job_id} to workspace {profile_used}? [y/N]: ")
            except Exception:
                confirm = "n"
            if confirm.strip().lower() not in ("y", "yes"):
                print("Job submission cancelled by user.")
                return 0
        try:
            result = ops.trigger_job(args.job_id)
            print(f"Job {result.run_id} completed: {result.final_state}")
            if args.log_output:
                _write_log(args.log_output + ".job.json", result.raw)
        except JobFailedError as e:
            print(f"Job failed: {e}")
            if args.log_output:
                _write_log(args.log_output + ".job.error.json", str(e))
            return 5
        except JobTimeoutError as e:
            print(f"Job timeout: {e}")
            return 5
        except JobSubmissionError as e:
            print(f"Job submission error: {e}")
            return 5
        except WorkspaceOpsError as e:
            print(f"Workspace error during job run: {e}")
            return 5

    print("Validation succeeded.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
