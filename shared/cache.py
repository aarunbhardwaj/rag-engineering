"""Exact and embedding-similarity caches for RAG (used in NB25, NB52)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np


class ExactQueryCache:
    def __init__(self) -> None:
        self._store: Dict[str, Any] = {}

    def get(self, query: str) -> Optional[Any]:
        return self._store.get(query.strip().lower())

    def set(self, query: str, value: Any) -> None:
        self._store[query.strip().lower()] = value


class EmbeddingSimilarityCache:
    """Return cached value when query embedding cosine similarity exceeds threshold."""

    def __init__(self, threshold: float = 0.92) -> None:
        self.threshold = threshold
        self._entries: List[Tuple[np.ndarray, Any]] = []

    def lookup(self, query_emb: np.ndarray) -> Optional[Any]:
        for emb, value in self._entries:
            sim = float(
                np.dot(query_emb, emb)
                / (np.linalg.norm(query_emb) * np.linalg.norm(emb) + 1e-9)
            )
            if sim >= self.threshold:
                return value
        return None

    def add(self, query_emb: np.ndarray, value: Any) -> None:
        self._entries.append((query_emb, value))
