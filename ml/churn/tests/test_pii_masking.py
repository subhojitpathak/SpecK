import unittest
import ml.churn.train as train


class TestPIIMasking(unittest.TestCase):
    def test_hash_pii_email_deterministic(self):
        a = "user@example.com"
        h1 = train._hash_pii_email(a)
        h2 = train._hash_pii_email(a)
        self.assertEqual(h1, h2)
        self.assertIsInstance(h1, str)
        self.assertTrue(len(h1) > 0)

    def test_build_features_removes_email(self):
                # Use simple dict input to avoid pandas dependency
        df = [{"customer_id": "c1", "email": "a@b.com", "last_login_days": 1.0}]
        feats = train.build_features_from_customers(df)
        # feats is a list of dict rows
        self.assertIsInstance(feats, list)
        self.assertNotIn("email", feats[0])
        self.assertIn("email_hashed", feats[0])


if __name__ == "__main__":
    unittest.main()
