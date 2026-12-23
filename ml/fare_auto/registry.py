"""Team Standard: Mock model registry promotion shim.
"""
import os
import shutil
import json
from typing import Dict


def promote_to_staging(model_path: str, run_id: str, registry_dir: str, tracker, dry_run: bool = True) -> Dict:
    os.makedirs(registry_dir, exist_ok=True)
    staging_dir = os.path.join(registry_dir, "staging")
    os.makedirs(staging_dir, exist_ok=True)
    model_name = os.path.basename(model_path)
    dest = os.path.join(staging_dir, model_name)
    record = {"run_id": run_id, "model_name": model_name, "dest": dest, "dry_run": dry_run}
    # record audit via tracker if available
    try:
        tracker.log_event(run_id, {"event": "promote_called", "record": record})
    except Exception:
        pass
    if dry_run:
        return {**record, "status": "dry_run"}
    shutil.copy2(model_path, dest)
    try:
        tracker.log_event(run_id, {"event": "promote_completed", "dest": dest})
    except Exception:
        pass
    return {**record, "status": "promoted"}
