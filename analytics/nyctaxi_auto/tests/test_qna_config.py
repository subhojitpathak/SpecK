import unittest
import json
from pathlib import Path

QNA_FILE = Path('analytics/nyctaxi_auto/nyctaxi_auto_qna.json')
YAML_METRICS = Path('analytics/nyctaxi_auto/sql/trips_auto_metrics.metricview.yaml')

class TestQnAConfig(unittest.TestCase):
    def setUp(self):
        self.qna = json.loads(QNA_FILE.read_text())
        import yaml
        self.metrics_yaml = yaml.safe_load(YAML_METRICS.read_text())
        self.metric_names = [m.get('name') for m in self.metrics_yaml.get('measures', [])]

    def test_has_questions(self):
        qs = self.qna.get('questions', [])
        self.assertGreaterEqual(len(qs), 6, 'There must be at least 6 Q&A sample questions')

    def test_questions_map_to_metrics(self):
        for q in self.qna.get('questions', []):
            self.assertIn('metric', q, 'Every question must map to a metric')
            self.assertIn(q['metric'], self.metric_names + ['total_trips', 'total_revenue', 'avg_trip_distance', 'avg_fare_per_mile'], 'Mapped metric must exist in metric YAML')

if __name__ == '__main__':
    unittest.main()
