"""Team Standard: Typed exceptions for workspace operations.

Defines programmatic exceptions raised by the WorkspaceOps helper.
"""
from typing import Any


class WorkspaceOpsError(Exception):
    """Base class for workspace operations errors."""
    def __init__(self, message: str, raw: Any = None):
        super().__init__(message)
        self.raw = raw


class TableNotFoundError(WorkspaceOpsError):
    """Raised when a requested Unity Catalog table is not found."""


class WarehouseNotReadyError(WorkspaceOpsError):
    """Raised when a warehouse is not in a RUNNING state or reports an error."""


class JobSubmissionError(WorkspaceOpsError):
    """Raised when submitting a job run fails."""


class JobFailedError(WorkspaceOpsError):
    """Raised when a job run finishes with a failure state."""
    def __init__(self, message: str, run_id: int = None, raw: Any = None):
        super().__init__(message, raw=raw)
        self.run_id = run_id


class JobTimeoutError(WorkspaceOpsError):
    """Raised when polling a job run exceeds the configured timeout."""
