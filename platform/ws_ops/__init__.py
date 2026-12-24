"""Team Standard: platform.ws_ops package init

Lightweight workspace operations helpers for safe, non-destructive
inspection and automation using the Databricks Python SDK.
"""

from .client import WorkspaceOps
from .exceptions import *

__all__ = ["WorkspaceOps"]
