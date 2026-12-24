"""Team Standard: unit tests for platform.dbx_docs.index_helper

These tests are hermetic and read only the local fixture platform/dbx_docs/fixtures/sample_llms.txt
"""
import os
import unittest
from platform.dbx_docs import index_helper


FIXTURE = os.path.join(os.path.dirname(__file__), "..", "fixtures", "sample_llms.txt")


class TestIndexHelper(unittest.TestCase):

    def setUp(self):
        # normalize path
        self.fixture = os.path.normpath(FIXTURE)
        self.entries = index_helper.parse_index(self.fixture)

    def test_parse_index_returns_expected_structure(self):
        self.assertIsInstance(self.entries, list)
        self.assertGreaterEqual(len(self.entries), 4)
        for e in self.entries:
            self.assertIsInstance(e, dict)
            self.assertIn("title", e)
            self.assertIn("url", e)
            self.assertIsInstance(e["title"], str)
            self.assertIsInstance(e["url"], str)
        # Check first known title exists
        titles = [e["title"].lower() for e in self.entries]
        self.assertIn("unity catalog metric views", titles[0].lower())

    def test_search_keyword_matches_title_and_url(self):
        # Case-insensitive checks
        res_unity = index_helper.search(self.entries, "unity")
        self.assertTrue(len(res_unity) >= 1)
        self.assertTrue(any("unity" in e["title"].lower() or "unity" in e["url"].lower() for e in res_unity))

        res_serverless = index_helper.search(self.entries, "serverless")
        self.assertTrue(len(res_serverless) >= 1)
        self.assertTrue(any("serverless" in e["title"].lower() or "serverless" in e["url"].lower() for e in res_serverless))

        res_lakeflow = index_helper.search(self.entries, "lakeflow")
        self.assertTrue(len(res_lakeflow) >= 1)
        self.assertTrue(any("lake" in e["title"].lower() or "lake" in e["url"].lower() for e in res_lakeflow))

        res_python = index_helper.search(self.entries, "python sdk")
        self.assertTrue(len(res_python) >= 1)
        self.assertTrue(any("python" in e["title"].lower() or "python" in e["url"].lower() for e in res_python))

    def test_search_empty_query_returns_empty_list(self):
        self.assertEqual(index_helper.search(self.entries, ""), [])
        self.assertEqual(index_helper.search(self.entries, "   "), [])

    def test_search_nonexistent_returns_empty_list(self):
        self.assertEqual(index_helper.search(self.entries, "nonexistent_topic_abc123"), [])


if __name__ == "__main__":
    unittest.main()
