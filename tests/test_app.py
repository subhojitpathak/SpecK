import unittest
from fastapi.testclient import TestClient
from apps.order_monitor.server.app import create_app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_health(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("status", data)
        self.assertEqual(data["status"], "ok")

    def test_summary(self):
        resp = self.client.get("/api/summary")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("kpis", data)
        self.assertIn("trend", data)
        self.assertIsInstance(data["kpis"], list)
        self.assertIsInstance(data["trend"], list)
        self.assertGreaterEqual(len(data["kpis"]), 1)
        self.assertEqual(len(data["trend"]), 7)


if __name__ == "__main__":
    unittest.main()
