import unittest
from shop.request_id import ensure_request_id, is_uuid4


class TestRequestIDHelper(unittest.TestCase):
    def test_echo_existing_header(self):
        headers = {"X-Request-ID": "my-id-123"}
        result = ensure_request_id(headers)
        self.assertEqual(result, "my-id-123")

    def test_generate_uuid_when_missing(self):
        result = ensure_request_id({})
        self.assertTrue(is_uuid4(result))

    def test_is_uuid4_rejects_non_uuid(self):
        self.assertFalse(is_uuid4("not-a-uuid"))


if __name__ == "__main__":
    unittest.main()
