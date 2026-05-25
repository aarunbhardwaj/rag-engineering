"""
RAG Benchmarking and Automated Evaluation Framework

This module provides comprehensive benchmarking capabilities for RAG systems,
including automated evaluation suites, regression detection, and CI/CD integration.
"""

import json
import time
import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Callable, Tuple
from pathlib import Path
import numpy as np
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

from .metrics import (
    precision_at_k, recall_at_k, mean_reciprocal_rank, normalized_dcg,
    faithfulness_score, answer_relevance_score, latency_percentiles,
    throughput_rate, compute_confidence_interval, EvaluationResult
)


@dataclass
class BenchmarkQuery:
    """Individual query for benchmarking"""
    id: str
    question: str
    relevant_docs: List[str]
    ground_truth_answer: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchmarkResult:
    """Results from running a benchmark"""
    benchmark_id: str
    timestamp: datetime
    system_name: str
    metrics: Dict[str, float]
    query_results: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    execution_time_ms: float


class RAGSystem(ABC):
    """Abstract interface for RAG systems to be benchmarked"""
    
    @abstractmethod
    def retrieve_and_generate(self, query: str) -> Tuple[List[str], str]:
        """
        Process a query and return retrieved document IDs and generated answer.
        
        Args:
            query: Input question
            
        Returns:
            Tuple of (retrieved_document_ids, generated_answer)
        """
        pass
    
    @abstractmethod
    def get_system_info(self) -> Dict[str, Any]:
        """Return system configuration and metadata"""
        pass


class RAGBenchmark:
    """Individual benchmark containing queries and evaluation logic"""
    
    def __init__(self, benchmark_id: str, name: str, description: str,
                 queries: List[BenchmarkQuery], 
                 evaluation_config: Optional[Dict[str, Any]] = None):
        self.benchmark_id = benchmark_id
        self.name = name
        self.description = description
        self.queries = queries
        self.evaluation_config = evaluation_config or {}
        
    @classmethod
    def from_json(cls, file_path: Path) -> 'RAGBenchmark':
        """Load benchmark from JSON file"""
        with open(file_path, 'r') as f:
            data = json.load(f)
            
        queries = [
            BenchmarkQuery(
                id=q['id'],
                question=q['question'],
                relevant_docs=q['relevant_docs'],
                ground_truth_answer=q.get('ground_truth_answer'),
                metadata=q.get('metadata', {})
            )
            for q in data['queries']
        ]
        
        return cls(
            benchmark_id=data['benchmark_id'],
            name=data['name'],
            description=data['description'],
            queries=queries,
            evaluation_config=data.get('evaluation_config', {})
        )
        
    def save_to_json(self, file_path: Path):
        """Save benchmark to JSON file"""
        data = {
            'benchmark_id': self.benchmark_id,
            'name': self.name,
            'description': self.description,
            'evaluation_config': self.evaluation_config,
            'queries': [
                {
                    'id': q.id,
                    'question': q.question,
                    'relevant_docs': q.relevant_docs,
                    'ground_truth_answer': q.ground_truth_answer,
                    'metadata': q.metadata
                }
                for q in self.queries
            ]
        }
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)


class EvaluationSuite:
    """Collection of benchmarks with aggregated evaluation"""
    
    def __init__(self, suite_name: str, benchmarks: List[RAGBenchmark]):
        self.suite_name = suite_name
        self.benchmarks = benchmarks
        
    def add_benchmark(self, benchmark: RAGBenchmark):
        """Add a benchmark to the suite"""
        self.benchmarks.append(benchmark)
        
    def get_benchmark(self, benchmark_id: str) -> Optional[RAGBenchmark]:
        """Get benchmark by ID"""
        for benchmark in self.benchmarks:
            if benchmark.benchmark_id == benchmark_id:
                return benchmark
        return None
        
    def list_benchmarks(self) -> List[Dict[str, str]]:
        """List all benchmarks with metadata"""
        return [
            {
                'id': b.benchmark_id,
                'name': b.name,
                'description': b.description,
                'query_count': len(b.queries)
            }
            for b in self.benchmarks
        ]


class BenchmarkRunner:
    """Executes benchmarks and collects results"""
    
    def __init__(self, llm_judge_fn: Optional[Callable] = None,
                 max_workers: int = 4, timeout_seconds: int = 300):
        self.llm_judge_fn = llm_judge_fn
        self.max_workers = max_workers
        self.timeout_seconds = timeout_seconds
        
    def run_benchmark(self, benchmark: RAGBenchmark, 
                     rag_system: RAGSystem) -> BenchmarkResult:
        """
        Run a single benchmark against a RAG system.
        
        Args:
            benchmark: Benchmark to execute
            rag_system: RAG system to evaluate
            
        Returns:
            BenchmarkResult with metrics and detailed results
        """
        start_time = time.perf_counter()
        query_results = []
        
        # Process queries (potentially in parallel)
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_query = {
                executor.submit(self._evaluate_query, query, rag_system): query
                for query in benchmark.queries
            }
            
            for future in as_completed(future_to_query, timeout=self.timeout_seconds):
                query = future_to_query[future]
                try:
                    result = future.result()
                    query_results.append(result)
                except Exception as e:
                    print(f"Query {query.id} failed: {e}")
                    query_results.append({
                        'query_id': query.id,
                        'error': str(e),
                        'metrics': {}
                    })
        
        execution_time_ms = (time.perf_counter() - start_time) * 1000
        
        # Aggregate metrics across all queries
        aggregated_metrics = self._aggregate_metrics(query_results)
        
        return BenchmarkResult(
            benchmark_id=benchmark.benchmark_id,
            timestamp=datetime.now(),
            system_name=rag_system.get_system_info().get('name', 'unknown'),
            metrics=aggregated_metrics,
            query_results=query_results,
            metadata={
                'system_info': rag_system.get_system_info(),
                'benchmark_config': benchmark.evaluation_config,
                'query_count': len(benchmark.queries)
            },
            execution_time_ms=execution_time_ms
        )
        
    def _evaluate_query(self, query: BenchmarkQuery, 
                       rag_system: RAGSystem) -> Dict[str, Any]:
        """Evaluate a single query against the RAG system"""
        start_time = time.perf_counter()
        
        try:
            # Get retrieval and generation results
            retrieved_docs, generated_answer = rag_system.retrieve_and_generate(query.question)
            query_latency_ms = (time.perf_counter() - start_time) * 1000
            
            # Compute retrieval metrics
            retrieval_metrics = {
                'precision_at_5': precision_at_k(retrieved_docs, query.relevant_docs, 5),
                'recall_at_5': recall_at_k(retrieved_docs, query.relevant_docs, 5),
                'precision_at_10': precision_at_k(retrieved_docs, query.relevant_docs, 10),
                'recall_at_10': recall_at_k(retrieved_docs, query.relevant_docs, 10),
            }
            
            # Compute generation metrics (if LLM judge available)
            generation_metrics = {}
            if self.llm_judge_fn and generated_answer:
                # Combine retrieved documents into context
                # This is a simplified approach - in practice you'd need doc content
                context = f"Retrieved documents: {', '.join(retrieved_docs[:5])}"
                
                generation_metrics = {
                    'faithfulness': faithfulness_score(
                        generated_answer, context, self.llm_judge_fn
                    ),
                    'answer_relevance': answer_relevance_score(
                        query.question, generated_answer, self.llm_judge_fn
                    )
                }
            
            return {
                'query_id': query.id,
                'question': query.question,
                'retrieved_docs': retrieved_docs,
                'generated_answer': generated_answer,
                'latency_ms': query_latency_ms,
                'metrics': {**retrieval_metrics, **generation_metrics}
            }
            
        except Exception as e:
            return {
                'query_id': query.id,
                'error': str(e),
                'metrics': {}
            }
            
    def _aggregate_metrics(self, query_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Aggregate metrics across all query results"""
        all_metrics = {}
        
        # Collect all metric values
        for result in query_results:
            if 'error' not in result:
                for metric_name, value in result['metrics'].items():
                    if metric_name not in all_metrics:
                        all_metrics[metric_name] = []
                    all_metrics[metric_name].append(value)
        
        # Compute aggregated statistics
        aggregated = {}
        for metric_name, values in all_metrics.items():
            if values:
                aggregated[f"{metric_name}_mean"] = np.mean(values)
                aggregated[f"{metric_name}_std"] = np.std(values)
                aggregated[f"{metric_name}_min"] = np.min(values)
                aggregated[f"{metric_name}_max"] = np.max(values)
        
        # Add success rate
        successful_queries = len([r for r in query_results if 'error' not in r])
        aggregated['success_rate'] = successful_queries / len(query_results)
        
        # Add latency statistics
        latencies = [r['latency_ms'] for r in query_results if 'latency_ms' in r]
        if latencies:
            latency_stats = latency_percentiles(latencies)
            aggregated.update({f"latency_{k}": v for k, v in latency_stats.items()})
        
        return aggregated
        
    def run_suite(self, suite: EvaluationSuite, 
                 rag_system: RAGSystem) -> List[BenchmarkResult]:
        """Run all benchmarks in a suite"""
        results = []
        for benchmark in suite.benchmarks:
            print(f"Running benchmark: {benchmark.name}")
            result = self.run_benchmark(benchmark, rag_system)
            results.append(result)
        return results


class RegressionDetector:
    """Detects performance regressions in benchmark results"""
    
    def __init__(self, baseline_results_path: Optional[Path] = None,
                 regression_threshold: float = 0.05):
        self.baseline_results_path = baseline_results_path
        self.regression_threshold = regression_threshold
        self.baseline_results: Dict[str, BenchmarkResult] = {}
        
        if baseline_results_path and baseline_results_path.exists():
            self._load_baseline_results()
            
    def _load_baseline_results(self):
        """Load baseline results from file"""
        with open(self.baseline_results_path, 'r') as f:
            data = json.load(f)
            
        for item in data:
            result = BenchmarkResult(
                benchmark_id=item['benchmark_id'],
                timestamp=datetime.fromisoformat(item['timestamp']),
                system_name=item['system_name'],
                metrics=item['metrics'],
                query_results=item['query_results'],
                metadata=item['metadata'],
                execution_time_ms=item['execution_time_ms']
            )
            self.baseline_results[item['benchmark_id']] = result
            
    def save_baseline(self, results: List[BenchmarkResult]):
        """Save results as new baseline"""
        if not self.baseline_results_path:
            raise ValueError("No baseline results path configured")
            
        data = []
        for result in results:
            data.append({
                'benchmark_id': result.benchmark_id,
                'timestamp': result.timestamp.isoformat(),
                'system_name': result.system_name,
                'metrics': result.metrics,
                'query_results': result.query_results,
                'metadata': result.metadata,
                'execution_time_ms': result.execution_time_ms
            })
            
        with open(self.baseline_results_path, 'w') as f:
            json.dump(data, f, indent=2)
            
        # Update in-memory baseline
        for result in results:
            self.baseline_results[result.benchmark_id] = result
            
    def detect_regressions(self, current_results: List[BenchmarkResult]) -> List[Dict[str, Any]]:
        """
        Detect regressions by comparing current results with baseline.
        
        Returns:
            List of regression reports
        """
        regressions = []
        
        for current in current_results:
            if current.benchmark_id not in self.baseline_results:
                continue
                
            baseline = self.baseline_results[current.benchmark_id]
            regression_report = self._compare_results(baseline, current)
            
            if regression_report['has_regression']:
                regressions.append(regression_report)
                
        return regressions
        
    def _compare_results(self, baseline: BenchmarkResult, 
                        current: BenchmarkResult) -> Dict[str, Any]:
        """Compare two benchmark results for regressions"""
        regressions = []
        
        # Compare key metrics
        key_metrics = [
            'precision_at_5_mean', 'recall_at_5_mean', 'faithfulness_mean',
            'answer_relevance_mean', 'latency_p95', 'success_rate'
        ]
        
        for metric in key_metrics:
            if metric in baseline.metrics and metric in current.metrics:
                baseline_val = baseline.metrics[metric]
                current_val = current.metrics[metric]
                
                # For latency metrics, lower is better
                if 'latency' in metric:
                    change = (current_val - baseline_val) / baseline_val
                    is_regression = change > self.regression_threshold
                else:
                    change = (baseline_val - current_val) / baseline_val  
                    is_regression = change > self.regression_threshold
                    
                if is_regression:
                    regressions.append({
                        'metric': metric,
                        'baseline_value': baseline_val,
                        'current_value': current_val,
                        'change_percent': change * 100,
                        'threshold_percent': self.regression_threshold * 100
                    })
        
        return {
            'benchmark_id': current.benchmark_id,
            'has_regression': len(regressions) > 0,
            'regression_count': len(regressions),
            'regressions': regressions,
            'baseline_timestamp': baseline.timestamp.isoformat(),
            'current_timestamp': current.timestamp.isoformat()
        }


class ContinuousEvaluation:
    """Continuous evaluation system for CI/CD integration"""
    
    def __init__(self, suite: EvaluationSuite, runner: BenchmarkRunner,
                 regression_detector: RegressionDetector):
        self.suite = suite
        self.runner = runner
        self.regression_detector = regression_detector
        
    def run_ci_evaluation(self, rag_system: RAGSystem,
                         fail_on_regression: bool = True) -> bool:
        """
        Run evaluation suitable for CI/CD pipeline.
        
        Returns:
            True if evaluation passes, False if regressions detected
        """
        print(f"Running CI evaluation with {len(self.suite.benchmarks)} benchmarks")
        
        # Run benchmarks
        results = self.runner.run_suite(self.suite, rag_system)
        
        # Check for regressions
        regressions = self.regression_detector.detect_regressions(results)
        
        # Report results
        self._report_ci_results(results, regressions)
        
        # Determine pass/fail
        has_regressions = len(regressions) > 0
        
        if has_regressions and fail_on_regression:
            print(f"❌ CI evaluation FAILED: {len(regressions)} regressions detected")
            return False
        else:
            print("✅ CI evaluation PASSED")
            return True
            
    def _report_ci_results(self, results: List[BenchmarkResult],
                          regressions: List[Dict[str, Any]]):
        """Report results in CI-friendly format"""
        print("\n" + "="*60)
        print("BENCHMARK RESULTS")
        print("="*60)
        
        for result in results:
            print(f"\nBenchmark: {result.benchmark_id}")
            print(f"Success Rate: {result.metrics.get('success_rate', 0):.2%}")
            print(f"Avg Precision@5: {result.metrics.get('precision_at_5_mean', 0):.3f}")
            print(f"Avg Latency P95: {result.metrics.get('latency_p95', 0):.1f}ms")
            
        if regressions:
            print("\n" + "="*60)
            print("REGRESSIONS DETECTED")
            print("="*60)
            
            for regression in regressions:
                print(f"\nBenchmark: {regression['benchmark_id']}")
                for reg in regression['regressions']:
                    print(f"  {reg['metric']}: {reg['change_percent']:+.1f}% "
                          f"(threshold: {reg['threshold_percent']:.1f}%)")


# =============================================================================
# EXAMPLE IMPLEMENTATIONS
# =============================================================================

class ExampleRAGSystem(RAGSystem):
    """Example RAG system implementation for testing"""
    
    def __init__(self, system_name: str = "example"):
        self.system_name = system_name
        
    def retrieve_and_generate(self, query: str) -> Tuple[List[str], str]:
        """Dummy implementation for testing"""
        # Simulate retrieval
        retrieved_docs = [f"doc_{i}" for i in range(5)]
        
        # Simulate generation
        answer = f"This is a generated answer for: {query}"
        
        # Add some realistic latency
        time.sleep(0.1)
        
        return retrieved_docs, answer
        
    def get_system_info(self) -> Dict[str, Any]:
        return {
            'name': self.system_name,
            'version': '1.0.0',
            'embedding_model': 'all-MiniLM-L6-v2',
            'llm_model': 'gpt-4o-mini'
        }


def create_example_benchmark() -> RAGBenchmark:
    """Create an example benchmark for testing"""
    queries = [
        BenchmarkQuery(
            id="q1",
            question="How does anomaly detection work?",
            relevant_docs=["docs-03", "blog-02"],
            ground_truth_answer="Anomaly detection uses machine learning to identify unusual patterns."
        ),
        BenchmarkQuery(
            id="q2", 
            question="How to set up data connectors?",
            relevant_docs=["docs-08", "docs-09"],
            ground_truth_answer="Navigate to Data Sources and select connector type."
        ),
        BenchmarkQuery(
            id="q3",
            question="Dashboard export not working",
            relevant_docs=["support-08", "support-09"],
            ground_truth_answer="Check export permissions and file format settings."
        )
    ]
    
    return RAGBenchmark(
        benchmark_id="orion_analytics_basic",
        name="Orion Analytics Basic Queries", 
        description="Basic retrieval queries for Orion Analytics corpus",
        queries=queries,
        evaluation_config={
            'retrieval_k': [5, 10],
            'enable_generation_metrics': True
        }
    )