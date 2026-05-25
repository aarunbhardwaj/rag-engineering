"""Notebook-safe sentence-transformer loading.

Note: import and encode with sentence-transformers *before* ``import faiss`` in
notebooks — on macOS, loading faiss first can segfault during model.encode().
"""

from __future__ import annotations

import os

from sentence_transformers import SentenceTransformer


def load_embedding_model(
    model_name: str = "all-MiniLM-L6-v2",
    device: str = "cpu",
) -> SentenceTransformer:
    """Load a sentence-transformer with settings that avoid Jupyter kernel crashes."""
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")
    os.environ.setdefault("TQDM_DISABLE", "1")
    try:
        from transformers.utils import disable_progress_bar
        from transformers.utils import logging as tf_logging

        disable_progress_bar()
        tf_logging.set_verbosity_error()
    except Exception:
        pass
    return SentenceTransformer(model_name, device=device)


def float_to_binary_codes(embs: "np.ndarray") -> "np.ndarray":
    """Pack sign bits of L2-normalised float vectors into uint8 rows."""
    import numpy as np

    return np.ascontiguousarray(
        np.packbits((embs > 0).astype(np.uint8), axis=1),
        dtype=np.uint8,
    )


def hamming_topk(query_codes: "np.ndarray", doc_codes: "np.ndarray", k: int) -> "np.ndarray":
    """Return doc indices with smallest Hamming distance (IndexBinaryFlat equivalent)."""
    import numpy as np

    x = np.bitwise_xor(doc_codes, query_codes[0])
    dists = np.sum(np.unpackbits(x, axis=1), axis=1)
    return np.argsort(dists)[:k]
