#!/usr/bin/env python3
"""
Rebuild curriculum:
- Strip boilerplate from notebooks 01-26
- Rewrite 27-62 with 01-26 pedagogical structure (rich markdown + eval + failure demos)
- Fix 51_horizontal_scaling.ipynb
- Generate 00_evaluation_harness.ipynb
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

from curriculum.builder import (  # noqa: E402
    EVAL_STANDARD,
    NB_DIR,
    SETUP_BASE,
    SETUP_HYBRID,
    NotebookSpec,
    build_notebook,
    strip_notebooks_01_26,
    write_notebook,
)
from curriculum.specs_27_34 import specs_27_34  # noqa: E402
from curriculum.specs_35_62 import specs_35_62  # noqa: E402


def write_harness() -> None:
    spec = NotebookSpec(
        0,
        "00_evaluation_harness.ipynb",
        "Evaluation Harness",
        "Cross-Notebook Retrieval Baseline",
        "Run a single hybrid-retrieval benchmark across all shared Orion queries.",
        "Comparing notebooks without a fixed eval set leads to false conclusions.",
        """## Why a Shared Evaluation Harness?

Notebooks 01–26 each teach a **technique**, but you need one place to answer: *did retrieval quality change?*

This harness runs **HybridRetriever** on:
- `EVAL_QUERIES` (core 3 queries)
- `EVAL_QUERIES_EXTENDED` (factual + error codes)
- `EVAL_QUERIES_MULTIHOP` (changelog-style)

Use it after modifying chunking, models, or fusion — not to judge generation quality (see NB16–17).""",
        """from shared.retrieval import HybridRetriever
retriever = HybridRetriever(DOCUMENTS)
print("Hybrid retriever ready")""",
        """results = {}
for name, pool in [
    ("core", EVAL_QUERIES),
    ("extended", EVAL_QUERIES_EXTENDED),
    ("multihop", EVAL_QUERIES_MULTIHOP),
]:
    scores = []
    for q, rel in pool.items():
        ids = [r["id"] for r in retriever.hybrid_search(q, k=5)]
        scores.append(precision_at_k(ids, rel, 5))
    results[name] = sum(scores) / len(scores) if scores else 0.0
    print(f"{name:10s} mean P@5 = {results[name]:.3f}  ({len(pool)} queries)")""",
        """import json
from pathlib import Path
out = Path("datasets/evaluation-sets/harness_latest.json")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(results, indent=2))
print("Wrote", out.resolve())""",
        "01_naive_rag.ipynb",
        20,
        setup=SETUP_HYBRID,
        eval_code="""# Full report
for q, rel in EVAL_QUERIES_EXTENDED.items():
    ids = [r["id"] for r in retriever.hybrid_search(q, k=3)]
    print(f"{q[:42]:42s} P@3={precision_at_k(ids, rel, 3):.2f}")""",
        takeaway_extra="Save `harness_latest.json` in CI to detect retrieval regressions when you change indexes.",
    )
    # patch REPO in demo - use absolute path in cell
    nb = build_notebook(spec)
    path = NB_DIR / spec.filename
    path.write_text(json.dumps(nb, indent=1))
    print(f"wrote {spec.filename}")


def main() -> None:
    n = strip_notebooks_01_26()
    print(f"Stripped boilerplate from {n} notebooks (01-26)")

    for spec in specs_27_34() + specs_35_62():
        write_notebook(NB_DIR / spec.filename, spec)
        print(f"wrote {spec.filename}")

    write_harness()
    print("Done.")


if __name__ == "__main__":
    main()
