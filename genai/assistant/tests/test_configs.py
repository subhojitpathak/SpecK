"""Team Standard: Tests for YAML config validators using unittest."""
import unittest
from pathlib import Path

from genai.assistant import validators


BASE = Path(__file__).resolve().parents[1]


class TestConfigs(unittest.TestCase):
    def setUp(self):
        self.base = BASE

    def test_validate_agent_bricks_spec(self):
        path = self.base / "agent_bricks_spec.yaml"
        validators.validate_agent_bricks_spec(str(path))
        text = path.read_text()
        self.assertIn("uc_robinhood_dev.testknight_test.trips_summary", text)

    def test_validate_gateway_config(self):
        path = self.base / "gateway_config.yaml"
        validators.validate_gateway_config(str(path))
        text = path.read_text()
        self.assertIn("rate_limit", text)
        self.assertIn("fallback_policy", text)
        self.assertIn("telemetry", text)

    def test_validate_scorer_config(self):
        path = self.base / "scorer_config.yaml"
        validators.validate_scorer_config(str(path))
        text = path.read_text()
        self.assertIn("groundedness", text)
        self.assertIn("correctness", text)
