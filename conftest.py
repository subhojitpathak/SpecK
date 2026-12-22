# Ensure repository root is on sys.path for tests run by pytest/unittest
import sys
import os
ROOT = os.path.dirname(__file__)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
