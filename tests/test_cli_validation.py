import unittest
from unittest.mock import patch, Mock
import builtins

from platform.ws_ops import cli


class TestCliValidation(unittest.TestCase):
    @patch.dict('os.environ', {}, clear=True)
    def test_validate_profile_missing(self):
        res = cli.validate_profile_and_connectivity(None)
        self.assertFalse(res.ok)
        self.assertIn('No Databricks CLI profile', res.details)

    @patch('platform.ws_ops.cli.WorkspaceClient')
    def test_validate_profile_success(self, mock_wc):
        mock_client = Mock()
        mock_client.catalogs = Mock()
        # Make catalogs.list succeed (non-exception) to simulate connectivity
        mock_client.catalogs.list.return_value = [Mock()]
        mock_wc.return_value = mock_client
        res = cli.validate_profile_and_connectivity('dev')
        self.assertTrue(res.ok)

    @patch('platform.ws_ops.cli.WorkspaceClient')
    @patch('platform.ws_ops.cli.input', return_value='n')
    def test_job_submission_cancelled(self, mock_input, mock_wc):
        # Setup client and ops
        mock_client = Mock()
        mock_client.tables = Mock()
        mock_wc.return_value = mock_client
        from platform.ws_ops.exceptions import TableNotFoundError
        with patch('platform.ws_ops.cli.WorkspaceOps.list_tables') as lt:
            lt.side_effect = TableNotFoundError('no tables')
            # Run main and expect non-zero exit code because listing tables failed
            rc = cli.main(['--profile', 'dev'])
            self.assertNotEqual(rc, 0)


if __name__ == '__main__':
    unittest.main()
