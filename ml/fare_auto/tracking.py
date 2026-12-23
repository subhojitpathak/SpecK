"""Team Standard: LocalTracker for file-based param/metric tracking.
"""
import json
import os
import threading
import uuid
from typing import Dict, Any, List


class LocalTracker:
    """A simple file-based tracker that logs runs to a directory.

    Each run is stored as JSON in tracker_dir/<run_id>.json
    """

    def __init__(self, tracker_dir: str = None):
        self.tracker_dir = tracker_dir or os.path.join("/tmp", "fare_auto_tracker")
        os.makedirs(self.tracker_dir, exist_ok=True)
        self._lock = threading.Lock()

    def _run_path(self, run_id: str) -> str:
        return os.path.join(self.tracker_dir, f"{run_id}.json")

    def start_run(self, run_name: str = None) -> str:
        run_id = str(uuid.uuid4())
        record = {"run_id": run_id, "run_name": run_name, "params": {}, "metrics": {}, "events": []}
        with self._lock:
            with open(self._run_path(run_id), "w", encoding="utf-8") as f:
                json.dump(record, f)
        return run_id

    def log_params(self, run_id: str, params: Dict[str, Any]):
        path = self._run_path(run_id)
        with self._lock:
            rec = self._read(path)
            rec.setdefault("params", {}).update(params)
            self._write(path, rec)

    def log_metrics(self, run_id: str, metrics: Dict[str, Any]):
        path = self._run_path(run_id)
        with self._lock:
            rec = self._read(path)
            rec.setdefault("metrics", {}).update(metrics)
            self._write(path, rec)

    def log_event(self, run_id: str, event: Dict[str, Any]):
        path = self._run_path(run_id)
        with self._lock:
            rec = self._read(path)
            rec.setdefault("events", []).append(event)
            self._write(path, rec)

    def get_run(self, run_id: str) -> Dict[str, Any]:
        path = self._run_path(run_id)
        return self._read(path)

    def list_runs(self) -> List[str]:
        files = [f for f in os.listdir(self.tracker_dir) if f.endswith(".json")]
        return [os.path.splitext(f)[0] for f in files]

    def _read(self, path: str) -> Dict[str, Any]:
        if not os.path.exists(path):
            raise FileNotFoundError(path)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _write(self, path: str, data: Dict[str, Any]):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
