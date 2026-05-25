"""
Centralized evaluation queries and ground truth for the Orion Analytics corpus.

Import in notebooks:
    from shared.eval import EVAL_QUERIES, get_relevant
"""

from __future__ import annotations

from typing import Dict, List

# Standard 3-query set used across most retrieval notebooks
EVAL_QUERIES: Dict[str, List[str]] = {
    "how does anomaly detection work": ["docs-03", "blog-02"],
    "setting up data connectors": ["docs-08", "docs-09"],
    "dashboard export not working": ["support-08", "support-09"],
}

# Extended set for evaluation / hybrid notebooks
EVAL_QUERIES_EXTENDED: Dict[str, List[str]] = {
    **EVAL_QUERIES,
    "error code OA-4051": ["support-07"],
    "Orion Analytics v2.4 release notes": ["changelog-04"],
    "API rate limit errors": ["support-06"],
}

# Multi-hop / graph-oriented queries
EVAL_QUERIES_MULTIHOP: Dict[str, List[str]] = {
    "features introduced after v2.3": ["changelog-05", "changelog-06", "changelog-07"],
}


def get_relevant(query: str, extended: bool = False) -> List[str]:
    """Return ground-truth document IDs for a query."""
    pool = EVAL_QUERIES_EXTENDED if extended else EVAL_QUERIES
    return list(pool.get(query, []))


def all_queries(extended: bool = False) -> List[str]:
    pool = EVAL_QUERIES_EXTENDED if extended else EVAL_QUERIES
    return list(pool.keys())
