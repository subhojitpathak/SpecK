"""Team Standard: WorkspaceOps helper wrapping databricks.sdk.WorkspaceClient.

Provides non-destructive helpers to list Unity Catalog tables, check SQL
warehouse status, and trigger & poll Jobs runs. All network calls are via
an injected databricks.sdk.WorkspaceClient instance so unit tests can mock it.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Any, List, Optional
import time

from .exceptions import (
    TableNotFoundError,
    WarehouseNotReadyError,
    JobSubmissionError,
    JobFailedError,
    JobTimeoutError,
    WorkspaceOpsError,
)


@dataclass
class ColumnInfo:
    name: str
    type: str
    nullable: bool = True


@dataclass
class TableInfo:
    name: str
    columns: List[ColumnInfo]


class WarehouseState(str, Enum):
    RUNNING = "RUNNING"
    STOPPED = "STOPPED"
    PENDING = "PENDING"
    ERROR = "ERROR"
    UNKNOWN = "UNKNOWN"


@dataclass
class WarehouseStatus:
    state: WarehouseState
    raw: Any


@dataclass
class JobRunResult:
    run_id: int
    final_state: str
    raw: Any


class WorkspaceOps:
    """Thin wrapper around databricks.sdk.WorkspaceClient for safe ops.

    The client is expected to expose subclients: unity_catalog (or tables),
    warehouses (or sql.warehouses), and jobs. Tests should mock the client
    with these attributes.
    """

    def __init__(self, client: Any, retries: int = 2, backoff_s: float = 0.5):
        self.client = client
        self.retries = retries
        self.backoff_s = backoff_s

    def _retry(self, fn, *args, **kwargs):
        attempt = 0
        while True:
            try:
                return fn(*args, **kwargs)
            except Exception as e:
                attempt += 1
                if attempt > self.retries:
                    raise WorkspaceOpsError("API call failed after retries", raw=e)
                time.sleep(self.backoff_s * (2 ** (attempt - 1)))

    def list_tables(self, catalog: str, schema: str) -> List[TableInfo]:
        """List tables in a Unity Catalog schema and return TableInfo list.

        Uses the SDK's tables.list(catalog_name=..., schema_name=...) or
        client.unity_catalog.list_tables; tests should mock the exact call.
        """
        # Try common SDK shapes
        try:
            # Preferred: SDK tables.list
            tables_iter = self._retry(
                lambda: self.client.tables.list(catalog_name=catalog, schema_name=schema)
            )
        except Exception:
            try:
                # Alternative older shape
                tables_iter = self._retry(
                    lambda: self.client.unity_catalog.list_tables(catalog_name=catalog, schema_name=schema)
                )
            except Exception as e:
                raise WorkspaceOpsError("Failed to list tables", raw=e)

        tables = []
        for t in tables_iter:
            # SDK Table objects usually have .name or .full_name and .columns
            tname = getattr(t, "name", None) or getattr(t, "full_name", None)
            columns_raw = getattr(t, "columns", None) or []
            columns = []
            for c in columns_raw:
                cname = getattr(c, "name", None)
                ctype = getattr(c, "type", None) or getattr(c, "data_type", None) or "unknown"
                cnull = getattr(c, "nullable", True)
                if cname:
                    columns.append(ColumnInfo(name=cname, type=ctype, nullable=cnull))
            if tname:
                tables.append(TableInfo(name=tname, columns=columns))
        if not tables:
            # If empty, raise a specific error to help callers
            raise TableNotFoundError(f"No tables found in {catalog}.{schema}")
        return tables

    def get_warehouse_status(self, warehouse_id: str) -> WarehouseStatus:
        """Query SQL Warehouse status and map to WarehouseState.

        Uses client.warehouses.get(id=...) or client.sql.warehouses.get(id=...).
        The returned payload is preserved in the WarehouseStatus.raw field.
        """
        try:
            # Try modern SDK
            resp = self._retry(lambda: self.client.warehouses.get(id=warehouse_id))
        except Exception:
            try:
                resp = self._retry(lambda: self.client.sql.warehouses.get(id=warehouse_id))
            except Exception as e:
                raise WorkspaceOpsError("Failed to get warehouse status", raw=e)

        # Response shapes vary; check common attributes
        lifecycle = getattr(resp, "state", None) or getattr(resp, "status", None) or getattr(resp, "life_cycle_state", None)
        # Normalize to uppercase string
        lifecycle_str = str(lifecycle).upper() if lifecycle is not None else "UNKNOWN"

        try:
            if isinstance(lifecycle_str, str):
                if "RUN" in lifecycle_str:
                    state = WarehouseState.RUNNING
                elif "STOP" in lifecycle_str or "INACTIVE" in lifecycle_str:
                    state = WarehouseState.STOPPED
                elif "PEND" in lifecycle_str or "STARTING" in lifecycle_str:
                    state = WarehouseState.PENDING
                elif "ERROR" in lifecycle_str or "FAILED" in lifecycle_str:
                    state = WarehouseState.ERROR
                else:
                    state = WarehouseState.UNKNOWN
            else:
                state = WarehouseState.UNKNOWN
        except Exception:
            state = WarehouseState.UNKNOWN

        return WarehouseStatus(state=state, raw=resp)

    def trigger_job(
        self,
        job_id: int,
        run_kwargs: Optional[dict] = None,
        timeout_s: int = 300,
        poll_interval_s: int = 5,
    ) -> JobRunResult:
        """Trigger a job run (non-destructive by design) and poll until terminal.

        Uses client.jobs.run_now(job_id=...) or client.jobs.submit(...).
        Returns JobRunResult on success or raises typed errors.
        """
        run_kwargs = run_kwargs or {}
        # Submit the job
        try:
            submit_resp = self._retry(lambda: self.client.jobs.run_now(job_id=job_id, **run_kwargs))
        except Exception:
            try:
                submit_resp = self._retry(lambda: self.client.jobs.submit(job_id=job_id, **run_kwargs))
            except Exception as e:
                raise JobSubmissionError("Failed to submit job run", raw=e)

        # Extract run_id from common shapes
        run_id = getattr(submit_resp, "run_id", None) or getattr(submit_resp, "runId", None) or getattr(submit_resp, "run_id", None)
        if run_id is None:
            # Some SDKs return a nested run object
            run_id = getattr(getattr(submit_resp, "run", None), "run_id", None)
        if run_id is None:
            raise JobSubmissionError("Job submission response did not include run_id", raw=submit_resp)

        # Poll for terminal state
        deadline = time.time() + timeout_s
        last_resp = None
        while time.time() < deadline:
            try:
                status = self._retry(lambda: self.client.jobs.get_run(run_id=run_id))
            except Exception:
                try:
                    status = self._retry(lambda: self.client.jobs.get(run_id=run_id))
                except Exception as e:
                    raise WorkspaceOpsError("Failed to poll job run status", raw=e)

            last_resp = status
            # Extract lifecycle/result
            life = getattr(status, "life_cycle_state", None) or getattr(status, "state", None) or getattr(status, "lifeCycleState", None)
            result = None
            if hasattr(status, "state"):
                state_obj = getattr(status, "state")
                result = getattr(state_obj, "result_state", None) or getattr(state_obj, "resultState", None) or getattr(state_obj, "state", None)
            else:
                result = getattr(status, "result_state", None) or getattr(status, "resultState", None)

            life_str = str(life).upper() if life is not None else ""
            result_str = str(result).upper() if result is not None else ""

            # Terminal conditions vary by platform; common success indicators include "SUCCESS" in result
            if "TERMINATED" in life_str or "TERMINAL" in life_str or "ENDED" in life_str or "SUCCESS" in result_str or "SKIPPED" in result_str:
                # Determine final state
                final = result_str or life_str
                if "SUCCESS" in final or "SKIPPED" in final:
                    return JobRunResult(run_id=run_id, final_state=final, raw=last_resp)
                else:
                    raise JobFailedError(f"Job {run_id} failed with state {final}", run_id=run_id, raw=last_resp)

            # Not terminal yet
            time.sleep(poll_interval_s)

        # Timeout
        raise JobTimeoutError(f"Job {run_id} did not reach terminal state within {timeout_s}s")

    def close(self):
        """Optional cleanup for client-backed resources."""
        # No-op for now; keep method for API completeness
        return None
