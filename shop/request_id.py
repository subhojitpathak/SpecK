"""Helpers for managing X-Request-ID values.

This module is framework-agnostic: handlers accept simple mapping-like headers
objects (case-insensitive lookups supported by the helper).
"""
from typing import Mapping, Any
import uuid


def ensure_request_id(headers: Mapping[str, Any]) -> str:
    """Return the exact X-Request-ID from headers if present and non-empty,
    otherwise generate and return a new UUIDv4 string (canonical dashed form).

    The headers argument is treated case-insensitively.
    """
    if headers is None:
        return str(uuid.uuid4())

    # Try typical dict-like get first
    try:
        value = headers.get("X-Request-ID")
    except Exception:
        # Fallback: iterate through keys for case-insensitive match
        value = None
        for k, v in getattr(headers, "items", lambda: [])():
            if k.lower() == "x-request-id":
                value = v
                break

    # If not found via direct get, try case-insensitive attribute access
    if value is None:
        # Some header objects expose a .get method that accepts case-insensitive keys,
        # but to be robust we also loop through items()
        try:
            for k, v in headers.items():
                if k.lower() == "x-request-id":
                    value = v
                    break
        except Exception:
            # Give up and proceed to generation
            value = None

    # Normalize empty strings to missing
    if value:
        return value

    return str(uuid.uuid4())


def is_uuid4(value: str) -> bool:
    """Return True if value is a valid UUIDv4 string (dashed or not)."""
    if not isinstance(value, str) or not value:
        return False
    try:
        u = uuid.UUID(value)
    except Exception:
        return False
    return u.version == 4
