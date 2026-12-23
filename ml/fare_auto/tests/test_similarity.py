"""Team Standard: Tests for EmbeddingIndex similarity operations."""
import unittest
import numpy as np
import tempfile
import os

from ml.fare_auto.similarity import EmbeddingIndex


def deterministic_embed(text: str):
    import numpy as np
    rng = np.random.RandomState(abs(hash(text)) % (2 ** 32))
    return rng.rand(8)


class TestSimilarity(unittest.TestCase):
    def test_index_build_and_query(self):
        idx = EmbeddingIndex()
        docs = [{"id": "doc1", "text": "short trip"}, {"id": "doc2", "text": "long trip"}, {"id": "doc3", "text": "medium trip"}]
        embs = np.vstack([deterministic_embed(d["text"]) for d in docs])
        idx.build(docs, embs)
        q = deterministic_embed("short trip")
        res = idx.query_by_embedding(q, top_k=2)
        self.assertEqual(len(res), 2)
        # top result should be doc1
        self.assertEqual(res[0]["doc"]["id"], "doc1")
        # save/load
        td = tempfile.mkdtemp(prefix="fare_index_")
        idx.save(td)
        idx2 = EmbeddingIndex()
        idx2.load(td)
        res2 = idx2.query_by_text("short trip", embed_fn=deterministic_embed, top_k=1)
        self.assertEqual(res2[0]["doc"]["id"], "doc1")


if __name__ == "__main__":
    unittest.main()
