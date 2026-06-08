#!/usr/bin/env python3
"""Create standard evaluation JSON files (no heavy optional deps)."""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from shared.eval import EVAL_QUERIES, EVAL_QUERIES_EXTENDED, EVAL_QUERIES_MULTIHOP  # noqa: E402


def _dataset(dataset_id: str, name: str, description: str, pool: dict) -> dict:
    return {
        "dataset_id": dataset_id,
        "name": name,
        "description": description,
        "source_corpus": "orion_analytics",
        "version": "1.0",
        "created_at": datetime.now().isoformat(),
        "metadata": {},
        "queries": [
            {
                "id": f"q{i:03d}",
                "question": q,
                "relevant_document_ids": rel,
                "ground_truth_answer": None,
                "difficulty": "medium",
                "query_type": "factual",
                "metadata": {},
            }
            for i, (q, rel) in enumerate(pool.items(), 1)
        ],
    }


def main() -> None:
    out = REPO / "datasets" / "evaluation-sets"
    out.mkdir(parents=True, exist_ok=True)

    specs = [
        ("orion_basic", "Orion Analytics Basic Evaluation", "Core retrieval queries", EVAL_QUERIES),
        (
            "orion_factual",
            "Orion Analytics Factual Queries",
            "Extended factual queries",
            {k: v for k, v in EVAL_QUERIES_EXTENDED.items() if k in EVAL_QUERIES or "error" in k or "rate" in k},
        ),
        (
            "orion_reasoning",
            "Orion Analytics Complex Reasoning",
            "Multi-hop style queries",
            EVAL_QUERIES_MULTIHOP,
        ),
    ]
    for dataset_id, name, desc, pool in specs:
        path = out / f"{dataset_id}.json"
        path.write_text(json.dumps(_dataset(dataset_id, name, desc, pool), indent=2))
        print(f"wrote {path} ({len(pool)} queries)")


if __name__ == "__main__":
    main()
