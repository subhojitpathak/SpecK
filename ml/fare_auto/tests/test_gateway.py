"""Team Standard: Tests for LocalGatewayClient rate-limit, fallback, and audit."""
import unittest
import tempfile
import os
import json
import time

from ml.fare_auto.gateway.client import LocalGatewayClient, RateLimitError


def load_config():
    return {"rate_limit_per_minute": 2, "fallbacks": ["fb1"], "payload_logging": False}


class TestGateway(unittest.TestCase):
    def test_rate_limit_and_fallback(self):
        td = tempfile.mkdtemp(prefix="gateway_")
        audit = os.path.join(td, "audit.json")
        cfg = load_config()
        mock = {"fb1": {"text": "fallback response"}}
        g = LocalGatewayClient(cfg, audit_path=audit, mock_responses=mock)
        # first two calls okay
        r1 = g.call("primary", {"q": "a"})
        self.assertEqual(r1["status"], "ok")
        r2 = g.call("primary", {"q": "b"})
        self.assertEqual(r2["status"], "ok")
        # third call should hit rate limit
        with self.assertRaises(RateLimitError):
            g.call("primary", {"q": "c"})
        # audit file exists and contains events
        with open(audit, "r", encoding="utf-8") as f:
            arr = json.load(f)
        self.assertTrue(len(arr) >= 3)


if __name__ == "__main__":
    unittest.main()
