"""Team Standard: Tests for EvaluationDriver and PDF generation."""
import unittest
import tempfile
import os
import json

from ml.fare_auto.similarity import EmbeddingIndex
from ml.fare_auto.qa.assistant import MockLLMClient
from ml.fare_auto.eval.evaluate import EvaluationDriver
from ml.fare_auto.report.generate_pdf import generate_pdf
from ml.fare_auto.utils.pii import mask_pii


def simple_embed(text: str):
    import numpy as np
    rng = np.random.RandomState(abs(hash(text)) % (2 ** 32))
    return rng.rand(16)


class TestEvalAndPDF(unittest.TestCase):
    def test_evaluation_and_pdf_outputs(self):
        td = tempfile.mkdtemp(prefix="eval_")
        # build index
        docs = [{"id": "doc1", "text": "2 mile trips cost 7", "pickup_zip": 12345}]
        idx = EmbeddingIndex()
        import numpy as np
        embs = np.vstack([simple_embed(d["text"]) for d in docs])
        idx.build(docs, embs)
        # mock LLM responses mapping prompts to answers that include doc1 id
        mock_llm = MockLLMClient(responses={"Question: What is the typical fare for a 2 mile trip?\nEvidence: ['doc1']": "doc1 says 7"})
        driver = EvaluationDriver(idx, mock_llm)
        qa_path = os.path.join(os.path.dirname(__file__), "data", "sample_qa.json")
        out = driver.run(qa_path, td)
        # evaluation.json exists
        eval_path = os.path.join(td, "evaluation.json")
        self.assertTrue(os.path.exists(eval_path))
        with open(eval_path, "r", encoding="utf-8") as f:
            d = json.load(f)
        self.assertIn("metrics", d)
        # PII should be masked from records
        for rec in d.get("records", []):
            self.assertNotIn("pickup_zip", rec)
        # generate pdf
        pdf_path = os.path.join(td, "exec_summary.pdf")
        generate_pdf(eval_path, pdf_path, title="Test")
        self.assertTrue(os.path.exists(pdf_path))
        with open(pdf_path, "rb") as f:
            header = f.read(4)
        self.assertEqual(header, b"%PDF")


if __name__ == "__main__":
    unittest.main()
