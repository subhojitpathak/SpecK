import unittest
from unittest.mock import MagicMock, Mock

from platform.ws_ops.client import WorkspaceOps, ColumnInfo, TableInfo, WarehouseState
from platform.ws_ops.exceptions import JobFailedError, JobTimeoutError, TableNotFoundError


class TestWorkspaceOpsClient(unittest.TestCase):
    def make_mock_client(self):
        client = Mock()
        # Subclients
        client.tables = Mock()
        client.unity_catalog = Mock()
        client.warehouses = Mock()
        client.sql = Mock()
        client.jobs = Mock()
        return client

    def test_list_tables_success(self):
        client = self.make_mock_client()
        # Mock a table object with name and columns
        col1 = Mock(name='col1')
        col1.name = 'tpep_pickup_datetime'
        col1.type = 'timestamp'
        col1.nullable = False
        col2 = Mock(name='col2')
        col2.name = 'trip_distance'
        col2.type = 'double'
        col2.nullable = True

        table = Mock()
        table.name = 'trips_summary'
        table.columns = [col1, col2]

        client.tables.list.return_value = [table]

        ops = WorkspaceOps(client)
        tables = ops.list_tables('uc_robinhood_dev', 'testknight_test')
        self.assertEqual(len(tables), 1)
        t = tables[0]
        self.assertEqual(t.name, 'trips_summary')
        self.assertEqual(len(t.columns), 2)
        self.assertEqual(t.columns[0].name, 'tpep_pickup_datetime')

    def test_list_tables_not_found_raises(self):
        client = self.make_mock_client()
        client.tables.list.return_value = []
        ops = WorkspaceOps(client)
        with self.assertRaises(TableNotFoundError):
            ops.list_tables('uc_robinhood_dev', 'testknight_test')

    def test_get_warehouse_status_running(self):
        client = self.make_mock_client()
        # Mock warehouses.get returning an object with state
        wh = Mock()
        wh.state = 'RUNNING'
        client.warehouses.get.return_value = wh
        ops = WorkspaceOps(client)
        status = ops.get_warehouse_status('ee1abbe5e98cb5e7')
        self.assertEqual(status.state, WarehouseState.RUNNING)

    def test_get_warehouse_status_error(self):
        client = self.make_mock_client()
        wh = Mock()
        wh.state = 'ERROR'
        client.warehouses.get.return_value = wh
        ops = WorkspaceOps(client)
        status = ops.get_warehouse_status('ee1abbe5e98cb5e7')
        self.assertEqual(status.state, WarehouseState.ERROR)

    def test_trigger_job_success(self):
        client = self.make_mock_client()
        # Mock run_now response
        submit_resp = Mock()
        submit_resp.run_id = 123
        client.jobs.run_now.return_value = submit_resp

        # Mock get_run to return pending then success
        status_pending = Mock()
        status_pending.life_cycle_state = 'PENDING'
        status_pending.state = Mock()
        status_pending.state.result_state = None

        status_success = Mock()
        status_success.life_cycle_state = 'TERMINATED'
        status_success.state = Mock()
        status_success.state.result_state = 'SUCCESS'

        client.jobs.get_run.side_effect = [status_pending, status_success]

        ops = WorkspaceOps(client)
        result = ops.trigger_job(1, timeout_s=5, poll_interval_s=0.01)
        self.assertEqual(result.run_id, 123)
        self.assertIn('SUCCESS', result.final_state)

    def test_trigger_job_failed_raises(self):
        client = self.make_mock_client()
        submit_resp = Mock()
        submit_resp.run_id = 456
        client.jobs.run_now.return_value = submit_resp

        status_failed = Mock()
        status_failed.life_cycle_state = 'TERMINATED'
        status_failed.state = Mock()
        status_failed.state.result_state = 'FAILED'

        client.jobs.get_run.return_value = status_failed

        ops = WorkspaceOps(client)
        with self.assertRaises(JobFailedError):
            ops.trigger_job(2, timeout_s=5, poll_interval_s=0.01)

    def test_trigger_job_timeout_raises(self):
        client = self.make_mock_client()
        submit_resp = Mock()
        submit_resp.run_id = 789
        client.jobs.run_now.return_value = submit_resp

        # Never return terminal state
        status_pending = Mock()
        status_pending.life_cycle_state = 'PENDING'
        status_pending.state = Mock()
        status_pending.state.result_state = None

        client.jobs.get_run.return_value = status_pending

        ops = WorkspaceOps(client)
        with self.assertRaises(JobTimeoutError):
            ops.trigger_job(3, timeout_s=0.01, poll_interval_s=0.01)


if __name__ == '__main__':
    unittest.main()
