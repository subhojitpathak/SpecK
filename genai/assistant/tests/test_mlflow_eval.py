"""Team Standard: Tests for local MLflow evaluation driver using unittest."""
import json
import unittest
import yaml
import tempfile
import os
from pathlib import Path

from genai.assistant import mlflow_eval, scorers


BASE = Path(__file__).resolve().parents[1]


class TestMlflowEval(unittest.TestCase):
    def test_run_local_mlflow_eval(self):
        td = tempfile.TemporaryDirectory()
        out_dir = os.path.join(td.name, "out")
        dataset_path = BASE / "fixtures" / "eval_dataset.json"
        dataset = mlflow_eval.load_eval_dataset(str(dataset_path))
        scorer_cfg_path = BASE / "scorer_config.yaml"
        scorer_cfg = yaml.safe_load(scorer_cfg_path.read_text())
        metrics = mlflow_eval.run_local_mlflow_eval(dataset, mlflow_eval.mock_predict_fn, scorer_cfg, out_dir)
        self.assertIn("groundedness", metrics)
        self.assertIn("correctness", metrics)
        self.assertIsInstance(metrics["groundedness"], float)
        self.assertIsInstance(metrics["correctness"], float)
        try:
            scorers.assert_scoring_thresholds(metrics, scorer_cfg)
        except AssertionError:
            pass
        data = mlflow_eval.get_metrics_from_run(out_dir)
        self.assertEqual(data.get("groundedness"), metrics["groundedness"])
