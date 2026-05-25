"""
Comprehensive RAG Evaluation Metrics

This module provides a unified set of evaluation metrics for RAG systems,
including retrieval quality, generation quality, system performance, and cost efficiency.
"""

import time
import statistics
from typing import List, Dict, Any, Tuple, Optional, Union
import numpy as np
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class EvaluationResult:
    """Container for evaluation results with metadata"""
    metric_name: str
    score: float
    metadata: Dict[str, Any]
    timestamp: datetime
    confidence_interval: Optional[Tuple[float, float]] = None


# =============================================================================
# RETRIEVAL METRICS
# =============================================================================

def precision_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    """
    Compute Precision@K - fraction of retrieved documents that are relevant.
    
    Args:
        retrieved_ids: Ordered list of retrieved document IDs
        relevant_ids: List of ground truth relevant document IDs
        k: Cut-off rank for evaluation
        
    Returns:
        Precision@K score between 0.0 and 1.0
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if not relevant_ids:
        return 0.0
        
    relevant_set = set(relevant_ids)
    retrieved_k = retrieved_ids[:k]
    hits = sum(1 for doc_id in retrieved_k if doc_id in relevant_set)
    return hits / min(k, len(retrieved_k)) if retrieved_k else 0.0


def recall_at_k(retrieved_ids: List[str], relevant_ids: List[str], k: int) -> float:
    """
    Compute Recall@K - fraction of relevant documents that are retrieved.
    
    Args:
        retrieved_ids: Ordered list of retrieved document IDs
        relevant_ids: List of ground truth relevant document IDs  
        k: Cut-off rank for evaluation
        
    Returns:
        Recall@K score between 0.0 and 1.0
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if not relevant_ids:
        return 0.0
        
    relevant_set = set(relevant_ids)
    retrieved_k = retrieved_ids[:k]
    hits = sum(1 for doc_id in retrieved_k if doc_id in relevant_set)
    return hits / len(relevant_set)


def mean_reciprocal_rank(ranked_lists: List[List[str]], 
                        relevant_lists: List[List[str]]) -> float:
    """
    Compute Mean Reciprocal Rank (MRR) across multiple queries.
    
    Args:
        ranked_lists: List of ranked document ID lists (one per query)
        relevant_lists: List of relevant document ID lists (one per query)
        
    Returns:
        MRR score between 0.0 and 1.0
    """
    if len(ranked_lists) != len(relevant_lists):
        raise ValueError("Ranked and relevant lists must have same length")
    if not ranked_lists:
        return 0.0
        
    reciprocal_ranks = []
    for ranked, relevant in zip(ranked_lists, relevant_lists):
        if not relevant:
            reciprocal_ranks.append(0.0)
            continue
            
        relevant_set = set(relevant)
        reciprocal_rank = 0.0
        for rank, doc_id in enumerate(ranked, start=1):
            if doc_id in relevant_set:
                reciprocal_rank = 1.0 / rank
                break
        reciprocal_ranks.append(reciprocal_rank)
        
    return statistics.mean(reciprocal_ranks)


def normalized_dcg(retrieved_ids: List[str], relevant_scores: Dict[str, float], k: int) -> float:
    """
    Compute Normalized Discounted Cumulative Gain (NDCG@K).
    
    Args:
        retrieved_ids: Ordered list of retrieved document IDs
        relevant_scores: Dict mapping document IDs to relevance scores (0-3 scale)
        k: Cut-off rank for evaluation
        
    Returns:
        NDCG@K score between 0.0 and 1.0
    """
    if k <= 0:
        raise ValueError("k must be positive")
    if not relevant_scores:
        return 0.0
        
    def dcg(scores: List[float]) -> float:
        """Compute DCG from relevance scores"""
        dcg_val = 0.0
        for i, score in enumerate(scores):
            dcg_val += (2**score - 1) / np.log2(i + 2)
        return dcg_val
    
    # Compute DCG for retrieved documents
    retrieved_k = retrieved_ids[:k]
    retrieved_scores = [relevant_scores.get(doc_id, 0.0) for doc_id in retrieved_k]
    dcg_retrieved = dcg(retrieved_scores)
    
    # Compute ideal DCG (IDCG) 
    all_scores = sorted(relevant_scores.values(), reverse=True)
    ideal_scores = all_scores[:k]
    idcg = dcg(ideal_scores)
    
    return dcg_retrieved / idcg if idcg > 0 else 0.0


# =============================================================================
# GENERATION QUALITY METRICS  
# =============================================================================

def faithfulness_score(answer: str, context: str, llm_judge_fn) -> float:
    """
    Measure faithfulness of generated answer to retrieved context.
    
    Args:
        answer: Generated answer text
        context: Retrieved context text
        llm_judge_fn: Function that takes (answer, context) and returns 0-1 score
        
    Returns:
        Faithfulness score between 0.0 and 1.0
    """
    if not answer.strip() or not context.strip():
        return 0.0
        
    try:
        score = llm_judge_fn(answer, context)
        return max(0.0, min(1.0, float(score)))
    except Exception as e:
        print(f"Faithfulness evaluation failed: {e}")
        return 0.0


def answer_relevance_score(question: str, answer: str, llm_judge_fn) -> float:
    """
    Measure relevance of generated answer to the input question.
    
    Args:
        question: Input question
        answer: Generated answer text  
        llm_judge_fn: Function that takes (question, answer) and returns 0-1 score
        
    Returns:
        Relevance score between 0.0 and 1.0
    """
    if not question.strip() or not answer.strip():
        return 0.0
        
    try:
        score = llm_judge_fn(question, answer)
        return max(0.0, min(1.0, float(score)))
    except Exception as e:
        print(f"Answer relevance evaluation failed: {e}")
        return 0.0


def context_precision_score(retrieved_contexts: List[str], 
                           ground_truth_contexts: List[str]) -> float:
    """
    Measure precision of retrieved contexts against ground truth.
    
    Args:
        retrieved_contexts: List of retrieved context strings
        ground_truth_contexts: List of ground truth context strings
        
    Returns:
        Context precision score between 0.0 and 1.0
    """
    if not retrieved_contexts or not ground_truth_contexts:
        return 0.0
        
    # Simple implementation using exact string matching
    # In practice, you might use semantic similarity
    relevant_count = 0
    for retrieved in retrieved_contexts:
        for ground_truth in ground_truth_contexts:
            if retrieved.strip().lower() in ground_truth.strip().lower():
                relevant_count += 1
                break
                
    return relevant_count / len(retrieved_contexts)


# =============================================================================
# SYSTEM PERFORMANCE METRICS
# =============================================================================

class LatencyTracker:
    """Helper class for tracking request latencies"""
    
    def __init__(self):
        self.latencies: List[float] = []
        
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        latency = (time.perf_counter() - self.start_time) * 1000  # Convert to ms
        self.latencies.append(latency)


def latency_percentiles(latencies: List[float]) -> Dict[str, float]:
    """
    Compute latency percentiles from a list of latency measurements.
    
    Args:
        latencies: List of latency values in milliseconds
        
    Returns:
        Dictionary with P50, P95, P99 percentiles and mean
    """
    if not latencies:
        return {"p50": 0.0, "p95": 0.0, "p99": 0.0, "mean": 0.0}
        
    sorted_latencies = sorted(latencies)
    n = len(sorted_latencies)
    
    return {
        "p50": sorted_latencies[int(0.5 * n)],
        "p95": sorted_latencies[int(0.95 * n)], 
        "p99": sorted_latencies[int(0.99 * n)],
        "mean": statistics.mean(latencies)
    }


def throughput_rate(request_count: int, time_window_seconds: float) -> float:
    """
    Compute requests per second throughput rate.
    
    Args:
        request_count: Number of requests processed
        time_window_seconds: Time window in seconds
        
    Returns:
        Requests per second
    """
    if time_window_seconds <= 0:
        return 0.0
    return request_count / time_window_seconds


def cost_per_query(total_cost_usd: float, query_count: int) -> float:
    """
    Compute average cost per query in USD.
    
    Args:
        total_cost_usd: Total cost in USD for the evaluation period
        query_count: Number of queries processed
        
    Returns:
        Average cost per query in USD
    """
    if query_count <= 0:
        return 0.0
    return total_cost_usd / query_count


# =============================================================================
# COMPOSITE METRICS
# =============================================================================

def rag_score(retrieval_score: float, generation_score: float, 
              weights: Tuple[float, float] = (0.6, 0.4)) -> float:
    """
    Compute composite RAG score from retrieval and generation quality.
    
    Args:
        retrieval_score: Retrieval quality score (0-1)
        generation_score: Generation quality score (0-1) 
        weights: (retrieval_weight, generation_weight) - should sum to 1.0
        
    Returns:
        Composite RAG score between 0.0 and 1.0
    """
    if abs(sum(weights) - 1.0) > 1e-6:
        raise ValueError("Weights must sum to 1.0")
        
    return weights[0] * retrieval_score + weights[1] * generation_score


def production_readiness_score(performance_metrics: Dict[str, float],
                              quality_metrics: Dict[str, float],
                              thresholds: Dict[str, float]) -> float:
    """
    Compute production readiness score based on performance and quality metrics.
    
    Args:
        performance_metrics: Dict with latency_p95, throughput, availability
        quality_metrics: Dict with precision, faithfulness, relevance
        thresholds: Dict with minimum acceptable values for each metric
        
    Returns:
        Production readiness score between 0.0 and 1.0
    """
    passing_checks = 0
    total_checks = 0
    
    for metric_name, value in {**performance_metrics, **quality_metrics}.items():
        if metric_name in thresholds:
            threshold = thresholds[metric_name]
            # For latency metrics, lower is better
            if 'latency' in metric_name.lower():
                passing_checks += 1 if value <= threshold else 0
            else:
                passing_checks += 1 if value >= threshold else 0
            total_checks += 1
            
    return passing_checks / total_checks if total_checks > 0 else 0.0


# =============================================================================
# EVALUATION UTILITIES
# =============================================================================

class MetricsCalculator:
    """Unified metrics calculator for RAG evaluation"""
    
    def __init__(self, llm_judge_fn=None):
        self.llm_judge_fn = llm_judge_fn
        self.latency_tracker = LatencyTracker()
        
    def evaluate_retrieval(self, retrieved_docs: List[str], 
                          relevant_docs: List[str],
                          k: int = 5) -> Dict[str, float]:
        """Compute retrieval metrics for a single query"""
        return {
            "precision_at_k": precision_at_k(retrieved_docs, relevant_docs, k),
            "recall_at_k": recall_at_k(retrieved_docs, relevant_docs, k),
        }
        
    def evaluate_generation(self, question: str, answer: str, 
                           context: str) -> Dict[str, float]:
        """Compute generation quality metrics"""
        metrics = {}
        
        if self.llm_judge_fn:
            metrics["faithfulness"] = faithfulness_score(answer, context, self.llm_judge_fn)
            metrics["answer_relevance"] = answer_relevance_score(question, answer, self.llm_judge_fn)
        else:
            print("Warning: No LLM judge function provided for generation metrics")
            
        return metrics
        
    def evaluate_system(self, latencies: List[float], 
                       request_count: int, time_window: float) -> Dict[str, float]:
        """Compute system performance metrics"""
        latency_stats = latency_percentiles(latencies)
        throughput = throughput_rate(request_count, time_window)
        
        return {
            **latency_stats,
            "throughput_rps": throughput
        }


def compute_confidence_interval(scores: List[float], 
                               confidence_level: float = 0.95) -> Tuple[float, float]:
    """
    Compute confidence interval for evaluation scores using bootstrap sampling.
    
    Args:
        scores: List of evaluation scores
        confidence_level: Confidence level (e.g., 0.95 for 95%)
        
    Returns:
        Tuple of (lower_bound, upper_bound)
    """
    if len(scores) < 2:
        return (0.0, 0.0)
        
    # Bootstrap sampling
    n_bootstrap = 1000
    bootstrap_means = []
    
    for _ in range(n_bootstrap):
        bootstrap_sample = np.random.choice(scores, size=len(scores), replace=True)
        bootstrap_means.append(np.mean(bootstrap_sample))
        
    alpha = 1 - confidence_level
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    
    lower_bound = np.percentile(bootstrap_means, lower_percentile)
    upper_bound = np.percentile(bootstrap_means, upper_percentile)
    
    return (lower_bound, upper_bound)