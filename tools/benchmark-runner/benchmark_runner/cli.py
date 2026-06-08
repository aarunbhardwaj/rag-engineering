#!/usr/bin/env python3
"""CLI for running retrieval benchmarks on Orion evaluation datasets."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from shared.corpus import DOCUMENTS  # noqa: E402
from shared.evaluation.datasets import load_benchmark_dataset  # noqa: E402
from shared.metrics import mean_reciprocal_rank, precision_at_k  # noqa: E402
from shared.retrieval import HybridRetriever  # noqa: E402


def run_evaluation(dataset_name: str, k: int = 5) -> dict:
    dataset = load_benchmark_dataset(dataset_name)
    retriever = HybridRetriever(DOCUMENTS)

    per_query = []
    p_at_k = []
    ranked = []
    relevant = []

    for q in dataset.queries:
        t0 = time.perf_counter()
        results = retriever.hybrid_search(q.question, k=k)
        latency_ms = (time.perf_counter() - t0) * 1000
        ids = [r["id"] for r in results]
        rel = q.relevant_document_ids
        p = precision_at_k(ids, rel, k)
        p_at_k.append(p)
        ranked.append(ids)
        relevant.append(rel)
        per_query.append(
            {
                "query_id": q.id,
                "question": q.question,
                "precision_at_k": p,
                "latency_ms": round(latency_ms, 2),
                "retrieved": ids[:k],
            }
        )

    summary = {
        "dataset": dataset_name,
        "system": "hybrid_retriever",
        "k": k,
        "num_queries": len(dataset.queries),
        "precision_at_k_mean": sum(p_at_k) / len(p_at_k) if p_at_k else 0.0,
        "mrr": mean_reciprocal_rank(ranked, relevant),
        "queries": per_query,
    }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RAG benchmark runner")
    sub = parser.add_subparsers(dest="command", required=True)

    ev = sub.add_parser("evaluate", help="Run hybrid retrieval benchmark")
    ev.add_argument("--dataset", default="orion_basic")
    ev.add_argument("--k", type=int, default=5)
    ev.add_argument("--output", type=Path, default=None)

    args = parser.parse_args(argv)
    if args.command == "evaluate":
        result = run_evaluation(args.dataset, k=args.k)
        text = json.dumps(result, indent=2)
        if args.output:
            args.output.write_text(text)
            print(f"Wrote {args.output}")
        else:
            print(text)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
