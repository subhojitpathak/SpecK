"""Team Standard: top-level unittest for trip_monitor_auto app

This top-level test ensures the app's key behaviors satisfy the repo-level
requirement that `python -m unittest discover -s tests` runs tests.
"""
import os
import unittest
import yaml
from fastapi.testclient import TestClient
from apps.trip_monitor_auto.app import app
from apps.trip_monitor_auto.persistence import FakeConnection, Repository
from apps.trip_monitor_auto.ui.components import render_kpi_card, render_trend_table


class ManifestTest(unittest.TestCase):
    def test_manifest_exists(self):
        path = os.path.join(os.path.dirname(__file__), "..", "apps", "trip_monitor_auto", "manifest.yml")
        self.assertTrue(os.path.exists(path), "manifest.yml must exist")
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        self.assertIn("resources", data)
        resources = data.get("resources", [])
        names = [r.get("name") for r in resources]
        self.assertIn("postgres", names)


class ApiTest(unittest.TestCase):
    def test_health_and_overview(self):
        # ensure USE_MOCK_BACKEND is true for predictable behavior
        os.environ["USE_MOCK_BACKEND"] = "true"
        client = TestClient(app)
        r = client.get('/api/health')
        self.assertEqual(r.status_code, 200)
        payload = r.json()
        self.assertIn('status', payload)
        self.assertIn('dependencies', payload)

        r2 = client.get('/api/trips/overview')
        self.assertEqual(r2.status_code, 200)
        p2 = r2.json()
        self.assertIn('total_trips', p2)


class PersistenceTest(unittest.TestCase):
    def test_overview_with_fake_conn(self):
        fake_row = (7, 1.5, 50.0, 3.3333)
        conn = FakeConnection(next_result=[fake_row])
        repo = Repository(lambda: conn)
        out = repo.overview()
        self.assertEqual(out['total_trips'], 7)
        self.assertAlmostEqual(out['avg_trip_distance'], 1.5)
        self.assertEqual(len(conn.executed), 1)
        self.assertIn('samples.nyctaxi.trips', conn.executed[0][0])

    def test_filters_and_alerts_mock(self):
        conn = FakeConnection(next_result=[('id','n',{'x':1},'owner','t')])
        repo = Repository(lambda: conn)
        repo.create_filter('f', {'a':1})
        repo.create_alert('a', {'b':2}, severity='critical')
        # get_filters/get_alerts with provider returning rows
        repo2 = Repository(lambda: conn)
        filters = repo2.get_filters()
        alerts = repo2.get_alerts()
        self.assertIsInstance(filters, list)
        self.assertIsInstance(alerts, list)


class UiTest(unittest.TestCase):
    def test_kpi_and_trend_states(self):
        l = render_kpi_card('x', None, loading=True)
        self.assertEqual(l['state'], 'LOADING')
        e = render_kpi_card('x', None)
        self.assertEqual(e['state'], 'EMPTY')
        err = render_kpi_card('x', None, error=Exception('z'))
        self.assertEqual(err['state'], 'ERROR')
        ok = render_kpi_card('x', 4.2)
        self.assertEqual(ok['state'], 'OK')

        t_loading = render_trend_table(None, loading=True)
        self.assertEqual(t_loading['state'], 'LOADING')
        t_empty = render_trend_table([])
        self.assertEqual(t_empty['state'], 'EMPTY')
        t_ok = render_trend_table([{'label':'a','value':0.2}])
        self.assertEqual(t_ok['state'], 'OK')


if __name__ == '__main__':
    unittest.main()
