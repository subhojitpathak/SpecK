import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from shop.middleware.fastapi_request_id import RequestIDMiddleware


class TestFastAPIRequestIDMiddleware(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.add_middleware(RequestIDMiddleware)

        @app.get("/")
        def read_root():
            return {"ok": True}

        self.client = TestClient(app)

    def test_echo_header(self):
        headers = {"X-Request-ID": "my-id-123"}
        r = self.client.get("/", headers=headers)
        self.assertEqual(r.status_code, 200)
        self.assertIn("X-Request-ID", r.headers)
        self.assertEqual(r.headers["X-Request-ID"], "my-id-123")

    def test_generate_uuid_when_missing(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("X-Request-ID", r.headers)
        # validate it's a v4 uuid by simple length and dashes structure
        val = r.headers["X-Request-ID"]
        # basic sanity checks
        self.assertTrue(len(val) >= 32)
        self.assertIn("-", val)


if __name__ == "__main__":
    unittest.main()
