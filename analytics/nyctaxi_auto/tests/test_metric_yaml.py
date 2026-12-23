import unittest
import yaml
from pathlib import Path

YAML_FILE = Path('analytics/nyctaxi_auto/sql/trips_auto_metrics.metricview.yaml')

class TestMetricYaml(unittest.TestCase):
    def setUp(self):
        self.data = yaml.safe_load(YAML_FILE.read_text())

    def test_yaml_parsed(self):
        self.assertIsInstance(self.data, dict)

    def test_measures_exist(self):
        measures = self.data.get('measures', [])
        names = [m.get('name') for m in measures]
        for expected in ['total_trips', 'total_revenue', 'avg_trip_distance', 'avg_fare_per_mile']:
            self.assertIn(expected, names, f'Metric {expected} must be defined')

    def test_references_summary_table(self):
        tables = self.data.get('tables', [])
        table_names = [t.get('name') for t in tables]
        self.assertIn('uc_robinhood_dev.testknight_test.trips_auto_summary', table_names)

if __name__ == '__main__':
    unittest.main()
