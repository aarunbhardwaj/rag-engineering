import matplotlib.pyplot as plt


def plot_scores(query: str, results_dict: dict) -> None:
    """Draw a grouped bar chart comparing retrieval scores across methods.

    Parameters
    ----------
    query : str
        The search query (used as the chart title).
    results_dict : dict[str, list[tuple[str, float]]]
        Keys are method names; values are lists of (doc_title, score) tuples.
    """
    methods = list(results_dict.keys())
    if not methods:
        return

    # Gather all doc titles across all methods
    all_titles: list = []
    for results in results_dict.values():
        for title, _ in results:
            if title not in all_titles:
                all_titles.append(title)

    import numpy as np

    x = np.arange(len(all_titles))
    width = 0.8 / max(len(methods), 1)

    fig, ax = plt.subplots(figsize=(max(8, len(all_titles) * 1.5), 5))
    for i, method in enumerate(methods):
        score_map = {title: score for title, score in results_dict[method]}
        scores = [score_map.get(t, 0.0) for t in all_titles]
        ax.bar(x + i * width, scores, width, label=method)

    ax.set_xticks(x + width * (len(methods) - 1) / 2)
    ax.set_xticklabels(all_titles, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Score")
    ax.set_title(f"Retrieval Scores: {query}")
    ax.legend()
    plt.tight_layout()
    plt.show()


def plot_chunk_distribution(chunks_by_strategy: dict) -> None:
    """Draw overlapping histograms of token counts per chunking strategy.

    Parameters
    ----------
    chunks_by_strategy : dict[str, list[int]]
        Keys are strategy names; values are lists of token counts.
    """
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = ["steelblue", "tomato", "forestgreen", "darkorange", "purple"]
    for idx, (strategy, token_counts) in enumerate(chunks_by_strategy.items()):
        color = colors[idx % len(colors)]
        ax.hist(
            token_counts,
            bins=30,
            alpha=0.55,
            label=strategy,
            color=color,
            edgecolor="white",
        )
    ax.set_xlabel("Token count per chunk")
    ax.set_ylabel("Frequency")
    ax.set_title("Chunk Size Distribution by Strategy")
    ax.legend()
    plt.tight_layout()
    plt.show()


def plot_overlap_venn(query_result_sets: list, query_labels: list) -> None:
    """Visualise document overlap across query result sets.

    Attempts to use matplotlib_venn for 2- or 3-set Venn diagrams.
    Falls back to a grouped bar chart when matplotlib_venn is not
    installed or set count != 2 or 3.

    Parameters
    ----------
    query_result_sets : list[set[str]]
        One set of retrieved doc IDs per query variant.
    query_labels : list[str]
        Human-readable label for each query variant.
    """
    n = len(query_result_sets)
    if n == 0:
        return

    # Try Venn diagram for 2 or 3 sets
    if n in (2, 3):
        try:
            from matplotlib_venn import venn2, venn3

            plt.figure(figsize=(7, 5))
            if n == 2:
                venn2(query_result_sets, set_labels=query_labels)
            else:
                venn3(query_result_sets, set_labels=query_labels)
            plt.title("Document Overlap Across Query Variants")
            plt.show()
            return
        except ImportError:
            pass  # Fall through to bar chart fallback

    # Fallback: grouped bar chart showing unique vs shared per query
    import numpy as np

    union_all = set().union(*query_result_sets)
    shared = set(query_result_sets[0])
    for s in query_result_sets[1:]:
        shared = shared & s

    unique_counts = [len(s - shared) for s in query_result_sets]
    shared_counts = [len(shared)] * n

    x = np.arange(n)
    width = 0.35
    fig, ax = plt.subplots(figsize=(max(6, n * 1.5), 5))
    ax.bar(x - width / 2, unique_counts, width, label="Unique to this query", color="steelblue")
    ax.bar(x + width / 2, shared_counts, width, label="Shared across all queries", color="tomato")
    ax.set_xticks(x)
    ax.set_xticklabels(query_labels, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel("Document count")
    ax.set_title("Document Overlap Across Query Variants")
    ax.legend()
    plt.tight_layout()
    plt.show()
