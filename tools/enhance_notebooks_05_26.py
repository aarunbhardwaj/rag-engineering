#!/usr/bin/env python3
"""Add production notes + shared eval cells to notebooks 05-26."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NB_DIR = REPO / "notebooks"

EXTRAS = {
    5: "- **Rewrite cache**: Cache deterministic rewrites; log drift when the LLM changes wording.",
    6: "- **Multi-query cost**: Each variant is a full retrieval — cap variants in production.",
    7: "- **HyDE hallucination**: Validate synthetic docs against corpus before retrieval.",
    8: "- **Graph freshness**: Rebuild entity graphs on corpus updates, not on every query.",
    9: "- **Agent loops**: Set max retrieval iterations and timeout budgets.",
    10: "- **ColBERT cost**: Late interaction is accurate but slow — use for rerank top-k only.",
    11: "- **Embedding drift**: Re-index when you change embedding models.",
    12: "- **Quantization recall**: Always measure recall@k after PQ/OPQ compression.",
    13: "- **Contextual chunks**: Prepend context at index time, not only at query time.",
    14: "- **Proposition index**: Smaller units improve precision but need parent-doc assembly.",
    15: "- **Parent-child**: Store parent_id on every child chunk for answer assembly.",
    16: "- **RAGAS cost**: LLM-judge metrics are expensive — sample in CI, full runs nightly.",
    17: "- **DeepEval**: Pin judge prompts and model versions for reproducible scores.",
    18: "- **SPLADE**: Sparse indexes are larger — monitor disk and merge policies.",
    19: "- **MMR**: λ trades relevance vs diversity — tune per use case.",
    20: "- **FLARE**: Active retrieval loops need hard stop conditions.",
    21: "- **Self-RAG**: Gate generation on retrieval confidence scores.",
    22: "- **Compression**: Measure answer quality after LLMLingua, not token count alone.",
    23: "- **Context order**: Lost-in-the-middle affects long prompts — put key docs first/last.",
    24: "- **Vector DB**: Use payload filters for tenant isolation in multi-tenant apps.",
    25: "- **Semantic cache**: Set similarity threshold high enough to avoid wrong answers.",
    26: "- **Tracing**: Propagate trace_id from API gateway through retrieval and generation.",
}

PROD_CODE = """# Latency + centralized eval (compare across notebooks)
import time
from shared.eval import EVAL_QUERIES
from shared.retrieval import HybridRetriever
from shared.metrics import precision_at_k

retriever = HybridRetriever(DOCUMENTS)
q = list(EVAL_QUERIES.keys())[0]
t0 = time.perf_counter()
_ = retriever.hybrid_search(q, k=5)
print(f"Hybrid baseline latency: {(time.perf_counter()-t0)*1000:.1f}ms")
for q, rel in list(EVAL_QUERIES.items())[:2]:
    ids = [r["id"] for r in retriever.hybrid_search(q, k=3)]
    print(f"  P@3={precision_at_k(ids, rel, 3):.2f}  {q[:42]}")
"""


def find_notebook(num: int) -> Path | None:
    matches = sorted(NB_DIR.glob(f"{num:02d}_*.ipynb"))
    return matches[0] if matches else None


def insert_before_takeaway(nb: dict, extra: str) -> bool:
    cells = nb["cells"]
    if any(
        c.get("cell_type") == "markdown"
        and "## Production notes" in "".join(c.get("source", []))
        for c in cells
    ):
        return False

    idx = len(cells) - 1
    for i, c in enumerate(cells):
        if c.get("cell_type") != "markdown":
            continue
        text = "".join(c.get("source", []))
        if "Takeaway" in text or "**Next**" in text:
            idx = i
            break

    md = (
        "## Production notes\n\n"
        "- **Latency**: Profile embed, retrieve, rerank, and generate separately.\n"
        "- **Failure gallery**: Log queries where retrieval returns empty or low scores.\n"
        "- **Shared eval**: Use `shared.eval.EVAL_QUERIES` for comparable metrics.\n"
        f"{extra}\n"
    )
    prod_md = {"cell_type": "markdown", "metadata": {}, "source": [md]}
    prod_code = {
        "cell_type": "code",
        "metadata": {},
        "source": [PROD_CODE],
        "outputs": [],
        "execution_count": None,
    }
    cells.insert(idx, prod_md)
    cells.insert(idx + 1, prod_code)
    return True


def fix_nb10_outputs(path: Path) -> None:
    nb = json.loads(path.read_text())
    for c in nb["cells"]:
        c["outputs"] = []
        c["execution_count"] = None
    path.write_text(json.dumps(nb, indent=1))


def main() -> None:
    enhanced = 0
    for num in range(5, 27):
        path = find_notebook(num)
        if not path:
            print(f"skip {num:02d}: not found")
            continue
        nb = json.loads(path.read_text())
        if insert_before_takeaway(nb, EXTRAS.get(num, "")):
            path.write_text(json.dumps(nb, indent=1))
            print(f"enhanced {path.name}")
            enhanced += 1
        else:
            print(f"already has production notes: {path.name}")

    nb10 = find_notebook(10)
    if nb10:
        fix_nb10_outputs(nb10)
        print(f"cleared outputs: {nb10.name}")

    print(f"Done. Enhanced {enhanced} notebooks.")


if __name__ == "__main__":
    main()
