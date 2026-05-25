def precision_at_k(retrieved_ids: list, relevant_ids: list, k: int) -> float:
    """Compute Precision@k.

    Parameters
    ----------
    retrieved_ids : list[str]
        Ordered list of retrieved document IDs.
    relevant_ids : list[str]
        Set of relevant document IDs for the query.
    k : int
        Cut-off rank. Must be a positive integer.

    Returns
    -------
    float
        |retrieved[:k] ∩ relevant| / k. Returns 0.0 if relevant_ids is empty.
        Denominator is always k, even if len(retrieved_ids) < k.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")
    if not relevant_ids:
        return 0.0
    relevant_set = set(relevant_ids)
    hits = sum(1 for doc_id in retrieved_ids[:k] if doc_id in relevant_set)
    return hits / k


def mean_reciprocal_rank(ranked_ids_list: list, relevant_ids_list: list) -> float:
    """Compute Mean Reciprocal Rank (MRR).

    Parameters
    ----------
    ranked_ids_list : list[list[str]]
        For each query, an ordered list of retrieved document IDs.
    relevant_ids_list : list[list[str]]
        For each query, the list of relevant document IDs.

    Returns
    -------
    float
        (1/|Q|) × Σ (1 / rank_of_first_relevant), where rank is 1-based.
        Queries with no relevant document found contribute 0.
        Queries where relevant_ids_list[i] is empty contribute 0.
    """
    if len(ranked_ids_list) != len(relevant_ids_list):
        raise ValueError(
            "ranked_ids_list and relevant_ids_list must have the same length"
        )
    if not ranked_ids_list:
        return 0.0
    total = 0.0
    for ranked, relevant in zip(ranked_ids_list, relevant_ids_list):
        if not relevant:
            continue
        relevant_set = set(relevant)
        for rank, doc_id in enumerate(ranked, start=1):
            if doc_id in relevant_set:
                total += 1.0 / rank
                break
    return total / len(ranked_ids_list)
