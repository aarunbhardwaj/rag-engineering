"""Build Jupyter notebooks matching the 01–26 pedagogical structure."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

REPO = Path(__file__).resolve().parents[2]
NB_DIR = REPO / "notebooks"

SETUP_BASE = '''import sys, os, time
_root = os.path.dirname(os.getcwd()) if os.path.basename(os.getcwd()) == "notebooks" else os.getcwd()
if _root not in sys.path:
    sys.path.insert(0, _root)

from shared.corpus import DOCUMENTS
from shared.eval import EVAL_QUERIES, EVAL_QUERIES_EXTENDED, get_relevant
from shared.metrics import precision_at_k, mean_reciprocal_rank

assert len(DOCUMENTS) == 36, f"Expected 36 documents, got {len(DOCUMENTS)}"
print(f"Loaded {len(DOCUMENTS)} documents across {len({d['source'] for d in DOCUMENTS})} source types")
'''

SETUP_HYBRID = SETUP_BASE + '''
from shared.retrieval import HybridRetriever
retriever = HybridRetriever(DOCUMENTS)
'''

EVAL_STANDARD = '''# ── Eval: P@3 on shared Orion queries ─────────────────────────────────────
for q, rel in EVAL_QUERIES.items():
    ids = [r["id"] for r in retriever.hybrid_search(q, k=3)]
    p3 = precision_at_k(ids, rel, 3)
    print(f"{q[:40]:40s} P@3={p3:.2f}  top={ids[:3]}")
mean_p3 = sum(
    precision_at_k([r["id"] for r in retriever.hybrid_search(q, 3)], rel, 3)
    for q, rel in EVAL_QUERIES.items()
) / len(EVAL_QUERIES)
print(f"Mean P@3: {mean_p3:.2f}")
'''


@dataclass
class NotebookSpec:
    num: int
    filename: str
    title: str
    subtitle: str
    objective: str
    failure_warning: str
    concept: str
    build: str
    demo: str
    failure: str
    next_file: str
    minutes: int = 30
    api_required: bool = False
    setup: str = field(default_factory=lambda: SETUP_HYBRID)
    eval_code: str = field(default_factory=lambda: EVAL_STANDARD)
    takeaway_extra: str = ""


def _md(lines: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": [lines]}


def _code(lines: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "source": [lines],
        "outputs": [],
        "execution_count": None,
    }


def build_notebook(spec: NotebookSpec) -> dict:
    api_line = "\n\n🔑 **API key required** for LLM cells.\n" if spec.api_required else "\n\n✅ **No API key** required for core cells.\n"
    header = (
        f"# {spec.num:02d} — {spec.title}: {spec.subtitle}\n\n"
        f"**Learning objective**: {spec.objective}\n\n"
        f"> ⚠️ **Failure mode**: {spec.failure_warning}\n\n"
        f"⏱ Estimated time: ~{spec.minutes} minutes"
        f"{api_line}"
    )
    takeaway = (
        f"## Takeaway\n\n{spec.objective}\n\n{spec.takeaway_extra}\n\n"
        f"**Next**: [{spec.next_file}]({spec.next_file})\n"
    )
    cells = [
        _md(header),
        _code(spec.setup),
        _md(spec.concept),
        _code(spec.build),
        _code(spec.demo),
        _code(spec.eval_code),
        _code(spec.failure),
        _md(takeaway),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def write_notebook(path: Path, spec: NotebookSpec) -> None:
    path.write_text(json.dumps(build_notebook(spec), indent=1))


def strip_production_boilerplate(nb: dict) -> bool:
    """Remove generic Production notes + HybridRetriever boilerplate cells."""
    cells = nb["cells"]
    out: List[dict] = []
    changed = False
    i = 0
    while i < len(cells):
        c = cells[i]
        if c.get("cell_type") == "markdown":
            text = "".join(c.get("source", []))
            if "## Production notes" in text:
                changed = True
                if i + 1 < len(cells) and cells[i + 1].get("cell_type") == "code":
                    nxt = "".join(cells[i + 1].get("source", []))
                    if "HybridRetriever" in nxt and (
                        "Hybrid baseline latency" in nxt or "Hybrid search latency" in nxt
                    ):
                        i += 2
                        continue
                i += 1
                continue
        out.append(c)
        i += 1
    nb["cells"] = out
    return changed


def strip_notebooks_01_26() -> int:
    count = 0
    for n in range(1, 27):
        matches = sorted(NB_DIR.glob(f"{n:02d}_*.ipynb"))
        if not matches:
            continue
        path = matches[0]
        nb = json.loads(path.read_text())
        if strip_production_boilerplate(nb):
            path.write_text(json.dumps(nb, indent=1))
            print(f"stripped boilerplate: {path.name}")
            count += 1
    return count
