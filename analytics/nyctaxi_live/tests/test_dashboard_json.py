import unittest
import json

class TestDashboardJSON(unittest.TestCase):
    def test_dashboard_json_parse_and_references(self):
        with open('analytics/nyctaxi_live/nyctaxi_live.lvdash.json','r') as f:
            data = json.load(f)
        self.assertIn('datasets', data)
        asset_names = [d.get('asset_name','') for d in data.get('datasets',[])]
        # ensure asset references are to the target UC schema
        for a in asset_names:
            self.assertTrue(a.startswith('uc_robinhood_dev.testknight_test'), f'dataset asset not in target schema: {a}')

if __name__ == '__main__':
    unittest.main()
