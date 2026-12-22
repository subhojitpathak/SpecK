import unittest
import json

class TestGenieSpace(unittest.TestCase):
    def test_genie_space_references_uc_assets(self):
        with open('analytics/nyctaxi_live/genie_space.json','r') as f:
            data = json.load(f)
        datasets = data.get('datasets', [])
        self.assertIn('uc_robinhood_dev.testknight_test.trips_summary', datasets)
        self.assertIn('uc_robinhood_dev.testknight_test.trips_metrics', datasets)

if __name__ == '__main__':
    unittest.main()
