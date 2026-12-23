"""Team Standard: PII masking utilities.
"""
from typing import Any, Dict, List

PII_FIELDS = {"pickup_zip", "dropoff_zip"}


def mask_pii(record_or_list):
    """Remove PII fields from a dict or list of dicts.

    Returns a copy with PII fields removed.
    """
    if record_or_list is None:
        return None
    if isinstance(record_or_list, list):
        return [mask_pii(r) for r in record_or_list]
    if not isinstance(record_or_list, dict):
        return record_or_list
    out = {k: v for k, v in record_or_list.items() if k not in PII_FIELDS}
    return out
