"""Team Standard: Local MLflow evaluation driver with deterministic mock predict.

Implements load_eval_dataset, mock_predict_fn, run_local_mlflow_eval and
get_metrics_from_run. Falls back to a JSON metrics writer if mlflow is not
available in the test environment.
"""
import json
import os
import tempfile
from typing import Callable, List, Dict

from .scorers import groundedness_scorer, correctness_scorer


def load_eval_dataset(path: str) -> List[Dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def mock_predict_fn(query: str) -> str:
    # deterministic, simple mapping for tests
    if "short trip" in query.lower():
        return "Less than $10"
    if "average trip" in query.lower() or "how long" in query.lower():
        return "About 15 minutes"
    return "I don't know"


def run_local_mlflow_eval(dataset: List[Dict], predict_fn: Callable[[str], str], scorer_config: Dict, output_dir: str) -> Dict:
    """Runs a simple eval loop and writes metrics to output_dir.

    Tries to use mlflow if available and MLFLOW_TRACKING_URI points to a local
    file store. If mlflow is not importable, writes metrics.json as fallback.
    """
    metrics = {"groundedness": 0.0, "correctness": 0.0}
    total = len(dataset)
    if total == 0:
        return metrics
    g_sum = 0.0
    c_sum = 0.0
    for rec in dataset:
        q = rec.get("inputs", {}).get("query", "")
        expected = rec.get("expectations", {})
        expected_answer = expected.get("expected_answer", "")
        expected_facts = expected.get("expected_facts", [])
        pred = predict_fn(q)
        g = groundedness_scorer(pred, expected_facts)
        c = correctness_scorer(pred, expected_answer)
        g_sum += g
        c_sum += c
    metrics["groundedness"] = g_sum / total
    metrics["correctness"] = c_sum / total

    # try to log with mlflow, otherwise write JSON
    try:
        import mlflow
        # respect environment MLFLOW_TRACKING_URI; ensure it's file:// or unset
        uri = os.environ.get("MLFLOW_TRACKING_URI")
        if uri and uri.startswith("file://"):
            mlflow.set_tracking_uri(uri)
        # create a simple run and log metrics
        mlflow.set_experiment("local_genai_eval")
        with mlflow.start_run():
            for k, v in metrics.items():
                mlflow.log_metric(k, float(v))
        # write a small summary file into output_dir to make retrieval deterministic
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "metrics.json"), "w", encoding="utf-8") as f:
            json.dump(metrics, f)
    except Exception:
        # fallback: write metrics to JSON
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, "metrics.json"), "w", encoding="utf-8") as f:
            json.dump(metrics, f)
    return metrics


def get_metrics_from_run(output_dir: str) -> Dict:
    path = os.path.join(output_dir, "metrics.json")
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
