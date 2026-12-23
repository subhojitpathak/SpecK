"""Team Standard: EmbeddingIndex for in-memory similarity search.
"""
import json
import os
import numpy as np
from typing import List, Dict, Any


class EmbeddingIndex:
    def __init__(self):
        self.docs: List[Dict[str, Any]] = []
        self.embeddings: np.ndarray = np.zeros((0,))

    def build(self, index_docs: List[Dict[str, Any]], index_embeddings: np.ndarray):
        assert len(index_docs) == index_embeddings.shape[0]
        self.docs = index_docs
        self.embeddings = np.array(index_embeddings)

    def query_by_embedding(self, vec: np.ndarray, top_k: int = 5):
        if self.embeddings.size == 0:
            return []
        vec = np.array(vec)
        # cosine similarity
        norms = np.linalg.norm(self.embeddings, axis=1) * (np.linalg.norm(vec) + 1e-12)
        sims = (self.embeddings @ vec) / (norms + 1e-12)
        idx = np.argsort(-sims)[:top_k]
        results = []
        for i in idx:
            results.append({"doc": self.docs[i], "score": float(sims[i])})
        return results

    def query_by_text(self, text: str, embed_fn, top_k: int = 5):
        vec = embed_fn(text)
        return self.query_by_embedding(vec, top_k=top_k)

    def save(self, path: str):
        os.makedirs(path, exist_ok=True)
        docs_path = os.path.join(path, "docs.json")
        emb_path = os.path.join(path, "embeddings.npy")
        with open(docs_path, "w", encoding="utf-8") as f:
            json.dump(self.docs, f)
        np.save(emb_path, self.embeddings)

    def load(self, path: str):
        docs_path = os.path.join(path, "docs.json")
        emb_path = os.path.join(path, "embeddings.npy")
        with open(docs_path, "r", encoding="utf-8") as f:
            self.docs = json.load(f)
        self.embeddings = np.load(emb_path)
