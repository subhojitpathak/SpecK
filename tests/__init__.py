"""Team Standard: package marker for tests discovery.
"""

This package exists so that `python -m unittest discover -s tests` can import the start
directory. It intentionally does not contain tests itself; tests are loaded from
analytics/nyctaxi_live/tests via the test importer.

The unittest discovery runner will call the load_tests protocol when importing
this package. Implement load_tests to delegate to the real test files located in
analytics/nyctaxi_live/tests so discovery works when the start directory is
`tests`.
"""

import os
import glob
import importlib.util
import unittest


def _discover_tests_from_dir(loader, start_dir, pattern):
    """Discover test modules by file and return a TestSuite.

    This avoids trying to import the start_dir as a package; instead we load
    each matching file as a module and ask the loader to load tests from it.
    """
    suite = unittest.TestSuite()
    pattern = pattern or 'test*.py'
    search = os.path.join(start_dir, pattern)
    for path in sorted(glob.glob(search)):
        # load module from file
        name = os.path.splitext(os.path.basename(path))[0]
        spec = importlib.util.spec_from_file_location(f"_deferred_tests.{name}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        suite.addTests(loader.loadTestsFromModule(module))
    return suite


def load_tests(loader, tests, pattern):
    return _discover_tests_from_dir(loader, os.path.join('analytics', 'nyctaxi_live', 'tests'), pattern)
