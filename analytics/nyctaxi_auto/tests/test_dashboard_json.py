import unittest
import json
from pathlib import Path

DASH_FILE = Path('analytics/nyctaxi_auto/nyctaxi_auto_exec_dashboard.json')

class TestDashboardJson(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(DASH_FILE.read_text())

    def test_json_parsed(self):
        self.assertIsInstance(self.data, dict)

    def test_datasets_reference_uc(self):
        datasets = self.data.get('datasets', [])
        asset_names = [d.get('asset_name') for d in datasets if 'asset_name' in d]
        self.assertTrue(any('uc_robinhood_dev.testknight_test' in a for a in asset_names), 'Datasets must reference uc_robinhood_dev.testknight_test')

    def test_has_four_kpi_tiles(self):
        pages = self.data.get('pages', [])
        widgets = []
        for p in pages:
            for l in p.get('layout', []):
                widgets.append(l.get('widget', {}))
        counters = [w for w in widgets if w.get('type') == 'counter']
        self.assertEqual(len(counters), 4, 'There should be 4 KPI counter widgets')

    def test_has_trend_chart(self):
        pages = self.data.get('pages', [])
        widgets = []
        for p in pages:
            for l in p.get('layout', []):
                widgets.append(l.get('widget', {}))
        lines = [w for w in widgets if w.get('type') == 'line']
        self.assertGreaterEqual(len(lines), 1, 'There should be at least one trend line chart')

if __name__ == '__main__':
    unittest.main()
