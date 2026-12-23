import os
import sys
import unittest
from pathlib import Path

# Ensure src is importable when running tests from repository root
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from fastapi.testclient import TestClient

from deviation_analytics.app import create_app
from deviation_analytics import health


class TestHealthEndpoint(unittest.TestCase):
    def setUp(self):
        # ensure clean env for each test
        if "APP_VERSION" in os.environ:
            del os.environ["APP_VERSION"]
        self.client = TestClient(create_app())

    def tearDown(self):
        if "APP_VERSION" in os.environ:
            del os.environ["APP_VERSION"]

    def test_health_status_and_content_type(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        content_type = response.headers.get("content-type", "")
        self.assertTrue(content_type.startswith("application/json"))

    def test_health_body_contains_status_and_version(self):
        os.environ["APP_VERSION"] = "TEST-V1"
        # recreate client to pick up env var
        client = TestClient(create_app())
        response = client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("version", data)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["version"], "TEST-V1")

    def test_health_version_fallback_non_empty(self):
        # Ensure APP_VERSION not set and package metadata likely absent
        if "APP_VERSION" in os.environ:
            del os.environ["APP_VERSION"]

        # Call get_app_version directly; it should not raise and should return non-empty
        version = health.get_app_version()
        self.assertIsInstance(version, str)
        self.assertTrue(len(version) > 0)


if __name__ == "__main__":
    unittest.main()
