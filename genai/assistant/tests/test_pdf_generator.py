"""Team Standard: Tests for the deterministic PDF generator using unittest."""
import unittest
from pathlib import Path

from genai.assistant import pdf_generator


BASE = Path(__file__).resolve().parents[1]


class TestPdfGenerator(unittest.TestCase):
    def test_pdf_generation(self):
        import tempfile
        import os
        td = tempfile.TemporaryDirectory()
        out_pdf = Path(td.name) / "report.pdf"
        input_json = BASE / "fixtures" / "sample_assistant_output.json"
        pdf_generator.generate_pdf_from_assistant_output(str(input_json), str(out_pdf))
        self.assertTrue(out_pdf.exists())
        with open(out_pdf, "rb") as f:
            header = f.read(4)
            self.assertEqual(header, b"%PDF")
            f.seek(0, 2)
            size = f.tell()
            self.assertGreater(size, 0)
