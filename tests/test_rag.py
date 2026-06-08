"""Core unit tests for shared RAG utilities (no GPU / heavy models)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from shared.eval import EVAL_QUERIES, get_relevant  # noqa: E402
from shared.metrics import mean_reciprocal_rank, precision_at_k  # noqa: E402


def test_precision_at_k():
    retrieved = ["a", "b", "c", "d"]
    relevant = ["b", "d"]
    assert precision_at_k(retrieved, relevant, 3) == pytest.approx(1 / 3)
    assert precision_at_k(retrieved, relevant, 1) == 0.0
    assert precision_at_k(retrieved, [], 3) == 0.0


def test_mrr():
    ranked = [["x", "a", "b"], ["c", "d"]]
    relevant = [["a"], ["c"]]
    assert mean_reciprocal_rank(ranked, relevant) == pytest.approx((0.5 + 1.0) / 2)


def test_eval_queries():
    assert len(EVAL_QUERIES) >= 3
    rel = get_relevant("how does anomaly detection work")
    assert "docs-03" in rel


def test_evaluation_datasets_exist():
    base = REPO / "datasets" / "evaluation-sets"
    for name in ("orion_basic.json", "orion_factual.json", "orion_reasoning.json"):
        path = base / name
        assert path.exists(), f"missing {path}"
        data = json.loads(path.read_text())
        assert len(data["queries"]) > 0


def test_llm_no_key():
    from shared.llm import get_provider

    # Without keys in env, provider may be empty or ollama if running locally
    assert get_provider() in ("", "openai", "anthropic", "ollama")
