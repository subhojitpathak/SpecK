import unittest
import datetime


class TestPredictionsContract(unittest.TestCase):
    def test_contract_example_df(self):
        # simple example dict list avoiding pandas dependency
        df = [
            {"customer_id": "c1", "churn_score": 0.1, "predicted_label": False, "scored_at": datetime.datetime(2023, 1, 1), "model_version": "1"},
            {"customer_id": "c2", "churn_score": 0.9, "predicted_label": True, "scored_at": datetime.datetime(2023, 1, 2), "model_version": "1"},
        ]
        expected_cols = ["customer_id", "churn_score", "predicted_label", "scored_at", "model_version"]
        for row in df:
            for c in expected_cols:
                self.assertIn(c, row)
        self.assertIsInstance(df[0]["churn_score"], float)
        self.assertIsInstance(df[0]["predicted_label"], bool)


if __name__ == "__main__":
    unittest.main()
