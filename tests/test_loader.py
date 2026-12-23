"""Team Standard: delegate discovery to analytics/nyctaxi_live/tests.

This test module exists solely to bridge unittest discovery when the start
directory is `tests`. It implements the load_tests protocol so that the real
project tests under analytics/nyctaxi_live/tests are discovered and run.
"""

import os
import glob
import importlib.util
import unittest


def _discover_tests_from_dir(loader, start_dir, pattern):
    suite = unittest.TestSuite()
    pattern = pattern or 'test*.py'
    search = os.path.join(start_dir, pattern)
    for path in sorted(glob.glob(search)):
        name = os.path.splitext(os.path.basename(path))[0]
        spec = importlib.util.spec_from_file_location(f"_deferred_tests.{name}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromModule(module))
    return suite


def load_tests(loader, tests, pattern):
    return _discover_tests_from_dir(loader, os.path.join('analytics', 'nyctaxi_live', 'tests'), pattern)
