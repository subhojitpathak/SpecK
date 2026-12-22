import unittest
import ml.churn.serving.config as config


class TestServingConfig(unittest.TestCase):
    def test_load_and_validate(self):
        cfg = config.load_serving_config("ml/churn/serving/endpoint.yaml")
        self.assertIn("endpoint_name", cfg)
        self.assertIn("served_entities", cfg)
        self.assertIn("traffic_config", cfg)
        self.assertIn("payload_logging", cfg)
        routes = cfg["traffic_config"]["routes"]
        total = sum(r["traffic_percentage"] for r in routes)
        self.assertEqual(total, 100)

    def test_invalid_traffic_raises(self):
        bad = {
            "endpoint_name": "x",
            "served_entities": [{"entity_name": "m"}],
            "traffic_config": {"routes": [{"served_entity_name": "m-1", "traffic_percentage": 50}]},
            "payload_logging": {"enabled": True},
        }
        with self.assertRaises(ValueError):
            config.validate_serving_schema(bad)


if __name__ == "__main__":
    unittest.main()
