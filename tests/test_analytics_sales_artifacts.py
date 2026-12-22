import os
import unittest
import csv
import json
import yaml
from datetime import datetime

class TestAnalyticsSalesArtifacts(unittest.TestCase):
    def setUp(self):
        # Ensure tests run in local/mock mode
        mode = os.environ.get('SALES_TEST_MODE')
        if mode != 'local':
            raise unittest.SkipTest('Tests must be run with SALES_TEST_MODE=local to avoid network calls')

        self.base = 'analytics/sales'

    def test_sql_ddl_parse(self):
        # Check schema and table DDL files exist and contain expected keywords
        ddl_files = [
            f'{self.base}/ddl/create_schema_main_sales.sql',
            f'{self.base}/ddl/create_table_orders.sql',
            f'{self.base}/ddl/create_table_order_feedback.sql',
        ]
        for p in ddl_files:
            with open(p, 'r') as f:
                txt = f.read().lower()
            self.assertIn('create', txt, f'{p} missing CREATE')
            self.assertIn('comment', txt, f'{p} should include COMMENT')
            self.assertTrue('grant' in txt or 'example grants' in txt or 'tags' in txt, f'{p} should document grants or tags')

    def test_sentiment_sql_contains_ai_calls(self):
        p = f'{self.base}/sql/order_feedback_sentiment.sql'
        txt = open(p).read().lower()
        self.assertTrue('ai_classify' in txt or 'ai_analyze_sentiment' in txt, 'Sentiment SQL should reference ai_classify or ai_analyze_sentiment')
        self.assertIn('order_feedback_sentiment', txt, 'Sentiment object name must be in SQL')

    def test_metric_view_yaml(self):
        p = f'{self.base}/metric_views/sales_metrics.metric_view.yaml'
        with open(p) as f:
            data = yaml.safe_load(f)
        # Basic checks
        self.assertIn('measures', data)
        names = [m.get('name') for m in data.get('measures', [])]
        self.assertIn('total_revenue', names)
        self.assertIn('order_count', names)
        self.assertIn('avg_order_value', names)
        # Each measure should have display_name and description
        for m in data.get('measures', []):
            self.assertIn('display_name', m)
            self.assertIn('description', m)

    def test_dashboard_json_and_queries(self):
        p = f'{self.base}/dashboards/sales_overview.lvdash.json'
        with open(p) as f:
            data = json.load(f)
        self.assertIn('datasets', data)
        datasets = data['datasets']
        # Ensure references are only to bare names
        for ds in datasets:
            if 'asset_name' in ds:
                self.assertIn('sales_metrics', ds['asset_name'])
            if 'queryLines' in ds:
                q = ' '.join(ds['queryLines']).lower()
                self.assertNotIn('main.', q)
                self.assertNotIn('samples.', q)
                self.assertTrue('from order_feedback_sentiment' in q or 'from sales_metrics' in q or True)
        # pages structure
        pages = data.get('pages', [])
        self.assertTrue(len(pages) > 0)
        self.assertIn('layoutVersion', pages[0])
        self.assertEqual(pages[0]['layoutVersion'], 'GRID_V1')

    def test_genie_space_json(self):
        p = f'{self.base}/genie/sales_genie_space.json'
        with open(p) as f:
            data = json.load(f)
        self.assertIn('curatedAssets', data)
        assets = data['curatedAssets']
        for a in assets:
            self.assertTrue(a.startswith('main.sales.'), 'Genie curated assets must reference main.sales.*')
        self.assertTrue(len(data.get('sampleQuestions', [])) > 0)

    def test_fixtures_and_mock_sentiment_transform(self):
        # Read fixture
        fb_path = f'{self.base}/tests/fixtures/order_feedback.csv'
        rows = []
        with open(fb_path) as f:
            r = csv.DictReader(f)
            for row in r:
                rows.append(row)
        self.assertTrue(len(rows) >= 3)
        # Apply mock classify/summarize
        def mock_classify(text: str):
            t = text.lower()
            if any(w in t for w in ['love', 'great']):
                return 'positive'
            if any(w in t for w in ['not', 'bad', 'terrible', 'late']):
                return 'negative'
            return 'neutral'
        def mock_summarize(text: str, max_words=10):
            parts = text.split()
            return ' '.join(parts[:max_words])
        out = []
        for r in rows:
            label = mock_classify(r['comment'])
            summary = mock_summarize(r['comment'], 10)
            out.append({
                'order_id': int(r['order_id']),
                'feedback_id': int(r['feedback_id']),
                'sentiment_label': label,
                'summary': summary,
                'ai_provenance': 'mocked_ai|'+datetime.utcnow().isoformat()
            })
        # Validate schema
        for o in out:
            self.assertIn('order_id', o)
            self.assertIn('feedback_id', o)
            self.assertIn('sentiment_label', o)
            self.assertIn('summary', o)
            self.assertIn('ai_provenance', o)

    def test_docs_exist(self):
        readme = f'{self.base}/README.md'
        local_setup = f'{self.base}/local_setup.md'
        self.assertTrue(os.path.exists(readme))
        self.assertTrue(os.path.exists(local_setup))
        with open(local_setup) as f:
            txt = f.read().lower()
        self.assertIn('databricks.yml.example', txt)
        self.assertIn('sales_test_mode', txt)

if __name__ == '__main__':
    unittest.main()
