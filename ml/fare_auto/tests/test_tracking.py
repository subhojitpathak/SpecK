"""Team Standard: Tests for LocalTracker and registry promotion shim."""
import os
import tempfile
import json
import unittest

from ml.fare_auto.tracking import LocalTracker
from ml.fare_auto.registry import promote_to_staging


class TestTracking(unittest.TestCase):
    def test_localtracker_logs_and_promote_dry_run(self):
        td = tempfile.mkdtemp(prefix="fare_auto_test_")
        tracker = LocalTracker(tracker_dir=td)
        run_id = tracker.start_run(run_name="utest")
        tracker.log_params(run_id, {"p": 1})
        tracker.log_metrics(run_id, {"m": 0.5})
        r = tracker.get_run(run_id)
        self.assertIn("params", r)
        self.assertIn("metrics", r)
        # test promote dry_run
        model_path = os.path.join(td, "model.pkl")
        with open(model_path, "wb") as f:
            f.write(b"fake")
        registry_dir = os.path.join(td, "registry")
        promo = promote_to_staging(model_path, run_id, registry_dir, tracker, dry_run=True)
        self.assertEqual(promo.get("status"), "dry_run")
        # audit event recorded
        r2 = tracker.get_run(run_id)
        events = r2.get("events", [])
        self.assertTrue(any(e.get("event") == "promote_called" for e in events))


if __name__ == "__main__":
    unittest.main()
