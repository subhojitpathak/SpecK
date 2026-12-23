"""Team Standard: Tests for training smoke-fit and tracker integration."""
import tempfile
import os
import time
import unittest

from ml.fare_auto.train import train_smoke_fit
from ml.fare_auto.tracking import LocalTracker


class TestTrain(unittest.TestCase):
    def test_train_smoke_fit_creates_model_and_logs_metrics(self):
        td = tempfile.mkdtemp(prefix="fare_auto_train_")
        tracker = LocalTracker(tracker_dir=td)
        start = time.perf_counter()
        out = train_smoke_fit(td, tracker=tracker, rng_seed=123)
        elapsed = time.perf_counter() - start
        self.assertIn("model_path", out)
        self.assertTrue(os.path.exists(out["model_path"]))
        self.assertIn("metrics", out)
        self.assertIn("rmse", out["metrics"])
        self.assertGreater(out["metrics"]["rmse"], 0)
        self.assertLess(elapsed, 30.0)
        # tracker record exists
        r = tracker.get_run(out["run_id"])
        self.assertIn("metrics", r)


if __name__ == "__main__":
    unittest.main()
