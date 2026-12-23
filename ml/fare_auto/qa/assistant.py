"""Team Standard: QAAssistant scaffold that uses EmbeddingIndex and an LLM client.
"""
from typing import List, Dict, Any

from ..similarity import EmbeddingIndex


class MockLLMClient:
    def __init__(self, responses: Dict[str, Any] = None):
        self.responses = responses or {}

    def generate(self, prompt: str) -> Dict[str, Any]:
        # deterministic mapping for tests
        return {"answer": self.responses.get(prompt, "mocked answer: " + prompt)}


class QAAssistant:
    def __init__(self, index: EmbeddingIndex, llm_client: MockLLMClient):
        self.index = index
        self.llm = llm_client

    def answer(self, question: str, top_k: int = 3) -> Dict[str, Any]:
        # retrieve
        docs = self.index.query_by_text(question, embed_fn=lambda t: _deterministic_embed(t), top_k=top_k)
        evidence_ids = [d["doc"].get("id") for d in docs]
        prompt = f"Question: {question}\nEvidence: {evidence_ids}"
        resp = self.llm.generate(prompt)
        # compute naive groundedness: fraction of evidence used in response (token overlap simple)
        resp_text = resp.get("answer", "")
        grounded = 0.0
        if evidence_ids:
            grounded = sum(1.0 for e in evidence_ids if str(e) in resp_text) / len(evidence_ids)
        return {"answer": resp_text, "evidence": evidence_ids, "groundedness": grounded}


# simple deterministic embed function used by index.query_by_text
def _deterministic_embed(text: str):
    # hash-based small vector
    import numpy as np
    h = abs(hash(text))
    rng = np.random.RandomState(h % (2 ** 32))
    return rng.rand(16)
