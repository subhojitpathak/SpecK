import unittest
from pathlib import Path

SQL_FILE = Path('analytics/nyctaxi_auto/sql/create_trips_auto_summary.sql')

class TestSqlSyntax(unittest.TestCase):
    def setUp(self):
        self.sql = SQL_FILE.read_text()

    def test_references_source_columns(self):
        for col in ['tpep_pickup_datetime', 'tpep_dropoff_datetime', 'trip_distance', 'fare_amount']:
            self.assertIn(col, self.sql, f'Missing source column {col} in SQL')

    def test_no_pii_columns(self):
        self.assertNotIn('pickup_zip', self.sql, 'PII pickup_zip must not be referenced')
        self.assertNotIn('dropoff_zip', self.sql, 'PII dropoff_zip must not be referenced')

    def test_targets_correct_schema(self):
        self.assertIn('uc_robinhood_dev.testknight_test.trips_auto_summary', self.sql,
                      'SQL must target uc_robinhood_dev.testknight_test.trips_auto_summary')

    def test_contains_comments(self):
        self.assertIn('COMMENT ON TABLE', self.sql, 'SQL should include COMMENT ON TABLE for governance')

    def test_has_case_categories(self):
        # look for category labels and CASE usage
        for label in ['short-ride', 'airport', 'commute', 'other']:
            self.assertIn(label, self.sql)
        self.assertIn('CASE', self.sql)

    def test_aggregations_present(self):
        self.assertIn('GROUP BY', self.sql, 'Aggregations (GROUP BY) should be present')
        self.assertIn('COUNT(1)', self.sql.upper() or self.sql, 'COUNT aggregate should be present')
        self.assertIn('SUM(fare_amount)', self.sql, 'SUM(fare_amount) aggregation should be present')

if __name__ == '__main__':
    unittest.main()
