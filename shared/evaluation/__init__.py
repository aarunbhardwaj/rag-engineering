"""
RAG Engineering Evaluation Framework

A comprehensive evaluation system for RAG pipelines including:
- Retrieval metrics (Precision@K, NDCG, MRR)
- Generation quality metrics (Faithfulness, Relevance) 
- System performance metrics (Latency, Throughput)
- Cost efficiency metrics
- Automated benchmarking and regression detection
"""

from .metrics import (
    # Retrieval metrics
    precision_at_k,
    recall_at_k, 
    mean_reciprocal_rank,
    normalized_dcg,
    
    # Generation metrics
    faithfulness_score,
    answer_relevance_score,
    context_precision_score,
    
    # System metrics
    latency_percentiles,
    throughput_rate,
    cost_per_query,
    
    # Composite metrics
    rag_score,
    production_readiness_score
)

from .benchmarks import (
    RAGBenchmark,
    EvaluationSuite,
    BenchmarkRunner,
    RegressionDetector
)

from .datasets import (
    SyntheticDataGenerator,
    EvaluationDataset,
    load_benchmark_dataset
)

def __getattr__(name: str):
    """Lazy import visualization (optional seaborn/plotly)."""
    if name in (
        "plot_evaluation_results",
        "create_benchmark_dashboard",
        "generate_evaluation_report",
    ):
        from . import visualization as viz

        return getattr(viz, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__version__ = "1.0.0"
__all__ = [
    # Metrics
    "precision_at_k", "recall_at_k", "mean_reciprocal_rank", "normalized_dcg",
    "faithfulness_score", "answer_relevance_score", "context_precision_score", 
    "latency_percentiles", "throughput_rate", "cost_per_query",
    "rag_score", "production_readiness_score",
    
    # Benchmarking
    "RAGBenchmark", "EvaluationSuite", "BenchmarkRunner", "RegressionDetector",
    
    # Datasets
    "SyntheticDataGenerator", "EvaluationDataset", "load_benchmark_dataset",
    
    # Visualization
    "plot_evaluation_results", "create_benchmark_dashboard", "generate_evaluation_report"
]