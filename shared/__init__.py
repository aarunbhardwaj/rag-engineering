"""Shared utilities for the RAG Engineering tutorial series."""

from shared.corpus import DOCUMENTS
from shared.metrics import mean_reciprocal_rank, precision_at_k

__all__ = ["DOCUMENTS", "precision_at_k", "mean_reciprocal_rank"]
