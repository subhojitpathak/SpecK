import unittest
import yaml

class TestMetricYAML(unittest.TestCase):
    def test_metric_yaml_parses_and_has_measures(self):
        with open('analytics/nyctaxi_live/sql/trips_metrics.metricview.yaml', 'r') as f:
            data = yaml.safe_load(f)
        self.assertIn('measures', data)
        names = [m.get('name') for m in data.get('measures', [])]
        expected = {'total_trips','total_fare_amount','avg_trip_distance','avg_fare_per_mile'}
        self.assertTrue(expected.issubset(set(names)), f'measures missing: {expected - set(names)}')

if __name__ == '__main__':
    unittest.main()
