# RAG Benchmark Runner

Automated benchmarking tool for evaluating RAG systems with CI/CD integration.

## Features

- **Automated Evaluation**: Run comprehensive benchmarks across multiple RAG configurations
- **Regression Detection**: Compare results against baselines to detect performance regressions  
- **CI/CD Integration**: GitHub Actions and Jenkins integration for continuous evaluation
- **Multi-Format Reporting**: Generate HTML, JSON, and markdown reports
- **Parallel Execution**: Run multiple benchmarks concurrently for faster evaluation

## Quick Start

### Command Line Usage

```bash
# Run basic evaluation
python -m benchmark_runner.cli evaluate --system naive_rag --dataset orion_basic

# Run with regression detection  
python -m benchmark_runner.cli evaluate --system hybrid_rag --dataset orion_basic --baseline results/baseline.json

# Generate comprehensive report
python -m benchmark_runner.cli report --results results/latest/ --output evaluation_report.html
```

### Python API Usage

```python
from benchmark_runner import BenchmarkRunner, EvaluationSuite
from shared.evaluation import load_benchmark_dataset

# Load dataset and create runner
dataset = load_benchmark_dataset("orion_basic")
runner = BenchmarkRunner(llm_judge_fn=your_llm_judge)

# Create your RAG system (implement RAGSystem interface)
rag_system = YourRAGSystem()

# Run evaluation
results = runner.run_benchmark(dataset, rag_system)

# Check for regressions
from shared.evaluation.benchmarks import RegressionDetector
detector = RegressionDetector(baseline_path="baseline.json")
regressions = detector.detect_regressions([results])
```

## Configuration

Create a `benchmark_config.yaml` file:

```yaml
# Benchmark configuration
benchmarks:
  - dataset: "orion_basic"
    name: "Basic RAG Evaluation"
    timeout: 300
    
  - dataset: "orion_reasoning"
    name: "Complex Reasoning"
    timeout: 600

# System configurations to test
systems:
  - name: "naive_rag"
    config:
      embedding_model: "all-MiniLM-L6-v2"
      vector_db: "faiss"
      
  - name: "hybrid_rag" 
    config:
      embedding_model: "all-MiniLM-L6-v2"
      vector_db: "qdrant"
      use_bm25: true
      
# Evaluation settings
evaluation:
  llm_judge: true
  confidence_intervals: true
  regression_threshold: 0.05
  
# Reporting
reporting:
  formats: ["html", "json"]
  include_charts: true
  upload_to_s3: false
```

## CI/CD Integration

### GitHub Actions

```yaml
name: RAG Evaluation
on: [push, pull_request]

jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      
      - uses: astral-sh/setup-uv@v5
      - name: Install dependencies
        run: uv sync --all-groups
        
      - name: Run RAG evaluation
        run: |
          python -m benchmark_runner.ci \
            --config benchmark_config.yaml \
            --fail-on-regression \
            --upload-results
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
```

### Jenkins Pipeline

```groovy
pipeline {
    agent any
    
    environment {
        OPENAI_API_KEY = credentials('openai-api-key')
    }
    
    stages {
        stage('Setup') {
            steps {
                sh 'uv sync --all-groups'
            }
        }
        
        stage('Evaluate') {
            steps {
                sh '''
                python -m benchmark_runner.ci \
                    --config benchmark_config.yaml \
                    --baseline-from-branch main \
                    --fail-on-regression
                '''
            }
        }
        
        stage('Report') {
            steps {
                publishHTML([
                    allowMissing: false,
                    alwaysLinkToLastBuild: true,
                    keepAll: true,
                    reportDir: 'reports',
                    reportFiles: 'evaluation_report.html',
                    reportName: 'RAG Evaluation Report'
                ])
            }
        }
    }
}
```

## Advanced Usage

### Custom Metrics

```python
from shared.evaluation.metrics import EvaluationResult

def custom_coherence_metric(answer: str, context: str) -> EvaluationResult:
    """Custom coherence scoring metric"""
    # Your scoring logic here
    score = calculate_coherence_score(answer, context)
    
    return EvaluationResult(
        metric_name="coherence_score",
        score=score,
        metadata={"method": "custom_coherence"},
        timestamp=datetime.now()
    )

# Register custom metric
runner.register_metric("coherence", custom_coherence_metric)
```

### Parallel Evaluation

```python
from concurrent.futures import ProcessPoolExecutor

# Run multiple configurations in parallel
configs = [
    {"embedding_model": "all-MiniLM-L6-v2", "use_reranking": False},
    {"embedding_model": "all-MiniLM-L6-v2", "use_reranking": True}, 
    {"embedding_model": "e5-large-v2", "use_reranking": False},
]

with ProcessPoolExecutor(max_workers=4) as executor:
    futures = []
    for config in configs:
        rag_system = create_rag_system(config)
        future = executor.submit(runner.run_benchmark, dataset, rag_system)
        futures.append((config, future))
    
    results = []
    for config, future in futures:
        result = future.result()
        result.metadata["config"] = config
        results.append(result)
```

## Output Formats

### JSON Report
```json
{
  "benchmark_id": "orion_basic",
  "timestamp": "2024-01-15T10:30:00Z",
  "system_name": "hybrid_rag",
  "metrics": {
    "precision_at_5_mean": 0.847,
    "recall_at_5_mean": 0.756,
    "faithfulness_mean": 0.821,
    "latency_p95": 245.6,
    "success_rate": 0.98
  },
  "query_results": [...],
  "execution_time_ms": 12450.2
}
```

### HTML Dashboard
Interactive dashboard with:
- Performance metrics visualization
- Latency distribution charts
- Regression analysis plots
- Query-level error analysis
- Configuration comparison tables

## Best Practices

### Evaluation Strategy
1. **Start Simple**: Begin with basic factual queries before complex reasoning
2. **Incremental Testing**: Add evaluation to CI/CD gradually  
3. **Baseline Management**: Maintain stable baselines for regression detection
4. **Regular Updates**: Refresh evaluation datasets as your system evolves

### Performance Optimization
1. **Cache LLM Judgments**: Avoid re-evaluating identical query/answer pairs
2. **Parallel Execution**: Use multiple workers for large benchmark suites
3. **Smart Sampling**: Use statistical sampling for very large datasets
4. **Early Termination**: Stop evaluation on critical failures

### Monitoring and Alerting
1. **Set Appropriate Thresholds**: Balance sensitivity vs. noise in regression detection
2. **Track Trends**: Monitor metric trends over time, not just point comparisons
3. **Multi-Dimensional**: Evaluate multiple aspects (quality, latency, cost)
4. **User Impact**: Correlate evaluation metrics with real user satisfaction

## Troubleshooting

### Common Issues

**High Evaluation Variance**
```python
# Use multiple runs and confidence intervals
runner = BenchmarkRunner(
    num_evaluation_runs=3,
    confidence_level=0.95
)
```

**LLM Judge Inconsistency**  
```python
# Use ensemble judging
def ensemble_judge(query, answer, context):
    scores = []
    for model in ["gpt-4o-mini", "claude-haiku-3-5"]:
        score = evaluate_with_model(query, answer, context, model)
        scores.append(score)
    return statistics.mean(scores)
```

**Slow Evaluation**
```python
# Enable caching and parallel processing
runner = BenchmarkRunner(
    max_workers=8,
    enable_caching=True,
    cache_ttl_hours=24
)
```

## Contributing

1. Add new benchmark datasets in `datasets/evaluation-sets/`
2. Implement custom metrics in `shared/evaluation/metrics.py`
3. Add visualization functions in `shared/evaluation/visualization.py`
4. Update CLI commands in `tools/benchmark-runner/cli.py`

## License

MIT License - see LICENSE file for details.