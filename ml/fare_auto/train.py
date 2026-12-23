"""Team Standard: Training smoke-fit for fare prediction.
"""
import os
import time
import json
import pickle
import tempfile
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from typing import Optional

from .tracking import LocalTracker
from .utils.pii import mask_pii


class ModelTrainingError(Exception):
    pass


def _generate_synthetic_dataset(n=500, rng_seed=42):
    rng = np.random.RandomState(rng_seed)
    trip_distance = rng.exponential(scale=2.0, size=n)  # miles
    trip_duration_minutes = trip_distance / (rng.uniform(8, 20, size=n)) * 60.0
    base_fare = 2.5
    fare = base_fare + 1.5 * trip_distance + 0.5 * trip_duration_minutes + rng.normal(scale=2.0, size=n)
    X = np.vstack([trip_distance, trip_duration_minutes]).T
    y = fare
    return X, y


def train_smoke_fit(output_dir: str, tracker: Optional[LocalTracker] = None, rng_seed: int = 42):
    os.makedirs(output_dir, exist_ok=True)
    tracker = tracker or LocalTracker()
    run_id = tracker.start_run(run_name="smoke_fit")
    start = time.perf_counter()
    try:
        X, y = _generate_synthetic_dataset(n=500, rng_seed=rng_seed)
        params = {"model": "LinearRegression", "n_samples": X.shape[0], "rng_seed": rng_seed}
        tracker.log_params(run_id, params)
        model = LinearRegression()
        model.fit(X, y)
        preds = model.predict(X)
        rmse = float(np.sqrt(mean_squared_error(y, preds)))
        metrics = {"rmse": rmse}
        tracker.log_metrics(run_id, metrics)
        model_path = os.path.join(output_dir, f"fare_model_{run_id}.pkl")
        # persist model (no PII in model)
        with open(model_path, "wb") as f:
            pickle.dump(model, f)
        tracker.log_event(run_id, {"event": "model_saved", "path": model_path})
        duration = time.perf_counter() - start
        tracker.log_metrics(run_id, {"train_time_seconds": duration})
        return {"model_path": model_path, "metrics": metrics, "params": params, "run_id": run_id}
    except Exception as e:
        tracker.log_event(run_id, {"event": "training_failed", "error": str(e)})
        raise ModelTrainingError(str(e))
