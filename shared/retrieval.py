"""
Shared retrieval utilities — dense FAISS + BM25 hybrid (used across notebooks).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


class HybridRetriever:
    """BM25 + dense retrieval with reciprocal rank fusion."""

    def __init__(
        self,
        documents: List[Dict],
        model_name: str = "all-MiniLM-L6-v2",
        rrf_k: int = 60,
    ):
        self.documents = documents
        self.doc_ids = [d["id"] for d in documents]
        self.texts = [d["content"] for d in documents]
        self.rrf_k = rrf_k

        self.model = SentenceTransformer(model_name)
        self.embs = self.model.encode(
            self.texts, show_progress_bar=False, convert_to_numpy=True
        ).astype("float32")
        faiss.normalize_L2(self.embs)

        dim = self.embs.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(self.embs)

        tokenized = [t.lower().split() for t in self.texts]
        self.bm25 = BM25Okapi(tokenized)

    def dense_search(self, query: str, k: int = 10) -> List[Tuple[str, float]]:
        q = self.model.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(q)
        scores, idxs = self.index.search(q, k)
        return [(self.doc_ids[i], float(s)) for i, s in zip(idxs[0], scores[0])]

    def sparse_search(self, query: str, k: int = 10) -> List[Tuple[str, float]]:
        scores = self.bm25.get_scores(query.lower().split())
        top = np.argsort(scores)[::-1][:k]
        return [(self.doc_ids[i], float(scores[i])) for i in top]

    def rrf_fuse(
        self,
        ranked_lists: List[List[str]],
        k: int = 5,
    ) -> List[Tuple[str, float]]:
        fused: Dict[str, float] = {}
        for ranked in ranked_lists:
            for rank, doc_id in enumerate(ranked):
                fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (self.rrf_k + rank + 1)
        return sorted(fused.items(), key=lambda x: x[1], reverse=True)[:k]

    def hybrid_search(self, query: str, k: int = 5) -> List[Dict]:
        dense = self.dense_search(query, k=k * 2)
        sparse = self.sparse_search(query, k=k * 2)
        fused = self.rrf_fuse(
            [[d for d, _ in dense], [d for d, _ in sparse]],
            k=k,
        )
        id_to_doc = {d["id"]: d for d in self.documents}
        return [
            {
                "id": doc_id,
                "title": id_to_doc[doc_id]["title"],
                "source": id_to_doc[doc_id]["source"],
                "score": score,
            }
            for doc_id, score in fused
            if doc_id in id_to_doc
        ]


def build_dense_index(
    documents: List[Dict],
    model_name: str = "all-MiniLM-L6-v2",
) -> Tuple[SentenceTransformer, faiss.IndexFlatIP, np.ndarray]:
    """Build FAISS index; returns model, index, embeddings."""
    model = SentenceTransformer(model_name)
    texts = [d["content"] for d in documents]
    embs = model.encode(texts, show_progress_bar=False, convert_to_numpy=True).astype(
        "float32"
    )
    faiss.normalize_L2(embs)
    index = faiss.IndexFlatIP(embs.shape[1])
    index.add(embs)
    return model, index, embs
