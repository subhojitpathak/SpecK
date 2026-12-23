"""Team Standard: LocalGatewayClient enforces simple rate-limits, fallback routing, and local audit.
"""
import json
import os
import time
from threading import Lock
from typing import Dict, Any, Optional


class RateLimitError(Exception):
    pass


class LocalGatewayClient:
    def __init__(self, config: Dict[str, Any], audit_path: str = None, mock_responses: Dict[str, Any] = None):
        self.config = config
        self.audit_path = audit_path or os.path.join("/tmp", "fare_auto_gateway_audit.json")
        self._lock = Lock()
        # simple counter: {endpoint: [(timestamp), ...]}
        self._calls = {}
        self.mock_responses = mock_responses or {}
        os.makedirs(os.path.dirname(self.audit_path), exist_ok=True)

    def _record_audit(self, event: Dict[str, Any]):
        with self._lock:
            if not os.path.exists(self.audit_path):
                with open(self.audit_path, "w", encoding="utf-8") as f:
                    json.dump([event], f)
                return
            with open(self.audit_path, "r", encoding="utf-8") as f:
                arr = json.load(f)
            arr.append(event)
            with open(self.audit_path, "w", encoding="utf-8") as f:
                json.dump(arr, f, indent=2)

    def call(self, endpoint_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        # enforce rate limit
        rate = self.config.get("rate_limit_per_minute", 60)
        now = time.time()
        window = 60.0
        self._calls.setdefault(endpoint_name, [])
        # drop old
        self._calls[endpoint_name] = [t for t in self._calls[endpoint_name] if t > now - window]
        if len(self._calls[endpoint_name]) >= rate:
            # log and raise
            event = {"endpoint": endpoint_name, "status": "rate_limited", "timestamp": now}
            self._record_audit(event)
            raise RateLimitError("rate limit exceeded")
        self._calls[endpoint_name].append(now)
        # simulate call: use mock_responses map
        resp = self.mock_responses.get(endpoint_name)
        if resp is None:
            # simulate endpoint failure -> try fallbacks
            fallbacks = self.config.get("fallbacks", [])
            for fb in fallbacks:
                self._record_audit({"endpoint": endpoint_name, "fallback_to": fb, "timestamp": now})
                resp = self.mock_responses.get(fb)
                if resp is not None:
                    break
        status = "success" if resp is not None else "failed"
        event = {"endpoint": endpoint_name, "status": status, "timestamp": now}
        self._record_audit(event)
        if resp is None:
            return {"status": "error", "error": "no endpoint available"}
        return {"status": "ok", "response": resp}
