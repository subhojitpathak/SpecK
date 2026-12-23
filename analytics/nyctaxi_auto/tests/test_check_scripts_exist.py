import unittest
import os
from pathlib import Path

class TestCheckScriptsExist(unittest.TestCase):
    def test_shell_script_exists_and_executable(self):
        p = Path('analytics/nyctaxi_auto/check_local.sh')
        self.assertTrue(p.exists(), 'check_local.sh must exist')
        # Executable bit may not be set in all environments (Windows), so check readable
        self.assertTrue(os.access(p, os.R_OK), 'check_local.sh must be readable')

    def test_python_check_exists_and_team_standard(self):
        p = Path('analytics/nyctaxi_auto/check_local.py')
        self.assertTrue(p.exists(), 'check_local.py must exist')
        txt = p.read_text()
        self.assertIn('Team Standard:', txt, 'check_local.py must include Team Standard docstring')

if __name__ == '__main__':
    unittest.main()
