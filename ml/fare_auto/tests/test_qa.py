"""Team Standard: Tests for QAAssistant and Supervisor using mocked LLM client."""
import unittest

from ml.fare_auto.similarity import EmbeddingIndex
from ml.fare_auto.qa.assistant import QAAssistant, MockLLMClient
from ml.fare_auto.qa.supervisor import Supervisor


def simple_embed(text: str):
    import numpy as np
    rng = np.random.RandomState(abs(hash(text)) % (2 ** 32))
    return rng.rand(16)


class TestQA(unittest.TestCase):
    def test_assistant_and_supervisor_flow(self):
        docs = [{"id": "doc1", "text": "2 mile trips usually cost 7 dollars"}]
        idx = EmbeddingIndex()
        import numpy as np
        embs = np.vstack([simple_embed(d["text"]) for d in docs])
        idx.build(docs, embs)
        # mock LLM client to return a string that contains doc1 id so groundedness>0
        llm = MockLLMClient(responses={"Question: q\nEvidence: ['doc1']": "doc1 says 7 dollars"})
        assistant = QAAssistant(idx, llm)
        res = assistant.answer("q")
        self.assertIn("answer", res)
        supervisor = Supervisor(groundedness_threshold=0.1)
        decision = supervisor.review(res)
        self.assertEqual(decision["action"], "accept")


if __name__ == "__main__":
    unittest.main()
