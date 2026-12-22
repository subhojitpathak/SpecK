import unittest
from unittest.mock import MagicMock

import ml.churn.vector.setup_index as setup_index
import ml.churn.vector.query as query
import yaml


class TestVectorConfigAndQuery(unittest.TestCase):
    def test_index_yaml_and_no_email(self):
        cfg = yaml.safe_load(open("ml/churn/vector/index.yaml"))
        self.assertEqual(cfg["index_type"], "DELTA_SYNC")
        spec = cfg.get("delta_sync_index_spec", {})
        self.assertIn("source_table", spec)
        self.assertIn("primary_key", spec)
        cols = spec.get("columns_to_sync", [])
        self.assertNotIn("email", [c.lower() for c in cols])

    def test_create_index_validates_no_email(self):
        cfg = yaml.safe_load(open("ml/churn/vector/index.yaml"))
        # should not raise
        res = setup_index.create_delta_sync_index(cfg, client=None)
        self.assertIsNotNone(res)
        # now inject email to fail
        bad = cfg.copy()
        bad["delta_sync_index_spec"] = bad.get("delta_sync_index_spec", {}).copy()
        bad["delta_sync_index_spec"]["columns_to_sync"] = ["ticket_id", "email"]
        with self.assertRaises(ValueError):
            setup_index.create_delta_sync_index(bad, client=None)

    def test_query_empty_results(self):
        mock_client = MagicMock()
        mock_client.query_index.return_value = None
        res = query.query_similar_tickets("hello", "idx", "ep", client=mock_client)
        self.assertEqual(res, [])

        class Resp:
            result = MagicMock()
            result.data_array = []

        mock_client.query_index.return_value = Resp()
        res2 = query.query_similar_tickets("hello", "idx", "ep", client=mock_client)
        self.assertEqual(res2, [])


if __name__ == "__main__":
    unittest.main()
