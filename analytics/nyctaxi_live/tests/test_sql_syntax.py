import unittest
import re

class TestSQLSyntax(unittest.TestCase):
    def setUp(self):
        with open('analytics/nyctaxi_live/sql/create_trips_summary.sql', 'r') as f:
            self.sql = f.read()

    def test_target_table_fully_qualified(self):
        self.assertIn('uc_robinhood_dev.testknight_test.trips_summary', self.sql)

    def test_reads_only_from_samples(self):
        # ensure samples.nyctaxi.trips is present as source
        self.assertIn('samples.nyctaxi.trips', self.sql)
        # ensure no CREATE/INSERT targets to samples.*
        forbidden = re.search(r"CREATE\s+TABLE\s+samples\.|INSERT\s+INTO\s+samples\.|CREATE\s+OR\s+REPLACE\s+TABLE\s+samples\.", self.sql, re.IGNORECASE)
        self.assertIsNone(forbidden, 'SQL must not write to samples.*')

    def test_pii_not_present(self):
        # pickup_zip and dropoff_zip must not be selected or persisted
        self.assertNotIn('pickup_zip', self.sql)
        self.assertNotIn('dropoff_zip', self.sql)

    def test_ai_functions_present(self):
        self.assertIn('ai_summarize', self.sql)
        self.assertIn('ai_classify', self.sql)

if __name__ == '__main__':
    unittest.main()
