"""
RAG Evaluation Visualization and Reporting

This module provides comprehensive visualization capabilities for RAG evaluation results,
including interactive dashboards, performance charts, and automated report generation.
"""

import json
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo

from .benchmarks import BenchmarkResult


# Set style defaults
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")


def plot_evaluation_results(results: List[BenchmarkResult], 
                           metrics: Optional[List[str]] = None,
                           save_path: Optional[Path] = None,
                           show_confidence_intervals: bool = True) -> None:
    """
    Create comprehensive visualization of evaluation results.
    
    Args:
        results: List of benchmark results to visualize
        metrics: Specific metrics to plot (if None, plots key metrics)
        save_path: Path to save the figure
        show_confidence_intervals: Whether to show error bars
    """
    if not results:
        print("No results to visualize")
        return
        
    # Default metrics to visualize
    if metrics is None:
        metrics = [
            'precision_at_5_mean', 'recall_at_5_mean', 'faithfulness_mean',
            'answer_relevance_mean', 'latency_p95', 'success_rate'
        ]
    
    # Create subplots
    n_metrics = len(metrics)
    n_cols = min(3, n_metrics)
    n_rows = (n_metrics + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(5 * n_cols, 4 * n_rows))
    if n_rows == 1:
        axes = [axes] if n_cols == 1 else axes
    else:
        axes = axes.flatten()
    
    # Extract data for plotting
    benchmark_names = [r.benchmark_id for r in results]
    
    for i, metric in enumerate(metrics):
        ax = axes[i] if len(axes) > 1 else axes
        
        values = []
        errors = []
        
        for result in results:
            if metric in result.metrics:
                values.append(result.metrics[metric])
                # Get std dev for error bars if available
                std_metric = metric.replace('_mean', '_std')
                if show_confidence_intervals and std_metric in result.metrics:
                    errors.append(result.metrics[std_metric])
                else:
                    errors.append(0)
            else:
                values.append(0)
                errors.append(0)
        
        # Create bar plot
        bars = ax.bar(benchmark_names, values, 
                     yerr=errors if show_confidence_intervals else None,
                     capsize=5, alpha=0.7)
        
        ax.set_title(f'{metric.replace("_", " ").title()}')
        ax.set_ylabel('Score')
        
        # Rotate x labels if needed
        if len(max(benchmark_names, key=len)) > 10:
            ax.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(errors) * 0.1,
                   f'{value:.3f}', ha='center', va='bottom', fontsize=8)
    
    # Hide unused subplots
    for i in range(len(metrics), len(axes)):
        axes[i].set_visible(False)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Evaluation plot saved to {save_path}")
    
    plt.show()


def plot_performance_trend(results_history: List[List[BenchmarkResult]], 
                          timestamps: List[datetime],
                          metric: str = 'precision_at_5_mean',
                          save_path: Optional[Path] = None) -> None:
    """
    Plot performance trends over time.
    
    Args:
        results_history: List of benchmark results for each time point
        timestamps: Corresponding timestamps
        metric: Metric to track over time
        save_path: Path to save the figure
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Organize data by benchmark
    benchmark_trends = {}
    
    for i, results in enumerate(results_history):
        timestamp = timestamps[i]
        for result in results:
            benchmark_id = result.benchmark_id
            if benchmark_id not in benchmark_trends:
                benchmark_trends[benchmark_id] = {'timestamps': [], 'values': []}
            
            if metric in result.metrics:
                benchmark_trends[benchmark_id]['timestamps'].append(timestamp)
                benchmark_trends[benchmark_id]['values'].append(result.metrics[metric])
    
    # Plot trends for each benchmark
    for benchmark_id, trend_data in benchmark_trends.items():
        ax.plot(trend_data['timestamps'], trend_data['values'], 
               marker='o', label=benchmark_id, linewidth=2, markersize=4)
    
    ax.set_title(f'Performance Trend: {metric.replace("_", " ").title()}')
    ax.set_xlabel('Time')
    ax.set_ylabel(metric.replace('_', ' ').title())
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Format x-axis
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Trend plot saved to {save_path}")
    
    plt.show()


def create_benchmark_dashboard(results: List[BenchmarkResult],
                              output_path: Path,
                              title: str = "RAG Evaluation Dashboard") -> None:
    """
    Create an interactive HTML dashboard using Plotly.
    
    Args:
        results: List of benchmark results
        output_path: Path to save the HTML dashboard
        title: Dashboard title
    """
    if not results:
        print("No results to create dashboard")
        return
    
    # Create subplot grid
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            'Retrieval Metrics', 'Generation Metrics', 
            'Performance Metrics', 'Success Rates',
            'Latency Distribution', 'Metric Correlation'
        ),
        specs=[
            [{"secondary_y": False}, {"secondary_y": False}],
            [{"secondary_y": False}, {"secondary_y": False}],
            [{"secondary_y": False}, {"secondary_y": False}]
        ]
    )
    
    # Prepare data
    benchmark_names = [r.benchmark_id for r in results]
    
    # 1. Retrieval Metrics
    precision_scores = [r.metrics.get('precision_at_5_mean', 0) for r in results]
    recall_scores = [r.metrics.get('recall_at_5_mean', 0) for r in results]
    
    fig.add_trace(
        go.Bar(name='Precision@5', x=benchmark_names, y=precision_scores,
               marker_color='lightblue'),
        row=1, col=1
    )
    fig.add_trace(
        go.Bar(name='Recall@5', x=benchmark_names, y=recall_scores,
               marker_color='lightcoral'),
        row=1, col=1
    )
    
    # 2. Generation Metrics
    faithfulness_scores = [r.metrics.get('faithfulness_mean', 0) for r in results]
    relevance_scores = [r.metrics.get('answer_relevance_mean', 0) for r in results]
    
    fig.add_trace(
        go.Bar(name='Faithfulness', x=benchmark_names, y=faithfulness_scores,
               marker_color='lightgreen'),
        row=1, col=2
    )
    fig.add_trace(
        go.Bar(name='Answer Relevance', x=benchmark_names, y=relevance_scores,
               marker_color='lightyellow'),
        row=1, col=2
    )
    
    # 3. Performance Metrics
    latencies = [r.metrics.get('latency_p95', 0) for r in results]
    
    fig.add_trace(
        go.Scatter(x=benchmark_names, y=latencies, mode='lines+markers',
                  name='Latency P95 (ms)', marker_color='orange'),
        row=2, col=1
    )
    
    # 4. Success Rates
    success_rates = [r.metrics.get('success_rate', 0) * 100 for r in results]
    
    fig.add_trace(
        go.Bar(name='Success Rate (%)', x=benchmark_names, y=success_rates,
               marker_color='darkgreen'),
        row=2, col=2
    )
    
    # 5. Latency Distribution (if multiple results available)
    if len(results) > 1:
        all_latencies = []
        labels = []
        for result in results:
            # Extract individual query latencies if available
            query_latencies = []
            for query_result in result.query_results:
                if 'latency_ms' in query_result:
                    query_latencies.append(query_result['latency_ms'])
                    
            if query_latencies:
                all_latencies.extend(query_latencies)
                labels.extend([result.benchmark_id] * len(query_latencies))
        
        if all_latencies:
            fig.add_trace(
                go.Histogram(x=all_latencies, nbinsx=20, name='Latency Distribution',
                           marker_color='purple', opacity=0.7),
                row=3, col=1
            )
    
    # 6. Metric Correlation Heatmap
    if len(results) >= 3:
        # Create correlation matrix
        metrics_data = {}
        key_metrics = ['precision_at_5_mean', 'recall_at_5_mean', 
                      'faithfulness_mean', 'answer_relevance_mean', 'latency_p95']
        
        for metric in key_metrics:
            metrics_data[metric] = [r.metrics.get(metric, 0) for r in results]
        
        df = pd.DataFrame(metrics_data)
        corr_matrix = df.corr()
        
        fig.add_trace(
            go.Heatmap(z=corr_matrix.values, x=corr_matrix.columns, 
                      y=corr_matrix.columns, colorscale='RdBu',
                      zmin=-1, zmax=1),
            row=3, col=2
        )
    
    # Update layout
    fig.update_layout(
        title=title,
        height=900,
        showlegend=True,
        template='plotly_white'
    )
    
    # Save dashboard
    pyo.plot(fig, filename=str(output_path), auto_open=False)
    print(f"Interactive dashboard saved to {output_path}")


def generate_evaluation_report(results: List[BenchmarkResult],
                             output_path: Path,
                             include_charts: bool = True,
                             template_path: Optional[Path] = None) -> None:
    """
    Generate a comprehensive evaluation report in HTML format.
    
    Args:
        results: List of benchmark results
        output_path: Path to save the HTML report
        include_charts: Whether to include visualization charts
        template_path: Path to custom HTML template
    """
    if not results:
        print("No results to generate report")
        return
    
    # Calculate summary statistics
    summary_stats = calculate_summary_statistics(results)
    
    # Generate HTML content
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>RAG Evaluation Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1, h2, h3 {{ color: #333; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            .metric-good {{ color: #28a745; }}
            .metric-warning {{ color: #ffc107; }}
            .metric-poor {{ color: #dc3545; }}
            .summary-box {{ background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <h1>RAG Evaluation Report</h1>
        <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        
        <div class="summary-box">
            <h2>Executive Summary</h2>
            <p><strong>Benchmarks Evaluated:</strong> {len(results)}</p>
            <p><strong>Average Precision@5:</strong> {summary_stats['avg_precision']:.3f}</p>
            <p><strong>Average Faithfulness:</strong> {summary_stats['avg_faithfulness']:.3f}</p>
            <p><strong>Average Latency P95:</strong> {summary_stats['avg_latency']:.1f}ms</p>
            <p><strong>Overall Success Rate:</strong> {summary_stats['avg_success_rate']:.1%}</p>
        </div>
        
        <h2>Detailed Results</h2>
        <table>
            <tr>
                <th>Benchmark</th>
                <th>Precision@5</th>
                <th>Recall@5</th>
                <th>Faithfulness</th>
                <th>Answer Relevance</th>
                <th>Latency P95 (ms)</th>
                <th>Success Rate</th>
            </tr>
    """
    
    for result in results:
        precision = result.metrics.get('precision_at_5_mean', 0)
        recall = result.metrics.get('recall_at_5_mean', 0)
        faithfulness = result.metrics.get('faithfulness_mean', 0)
        relevance = result.metrics.get('answer_relevance_mean', 0)
        latency = result.metrics.get('latency_p95', 0)
        success_rate = result.metrics.get('success_rate', 0)
        
        # Apply color coding based on performance
        precision_class = get_metric_class(precision, 0.7, 0.5)
        recall_class = get_metric_class(recall, 0.7, 0.5)
        faithfulness_class = get_metric_class(faithfulness, 0.8, 0.6)
        relevance_class = get_metric_class(relevance, 0.8, 0.6)
        latency_class = get_metric_class(latency, 500, 200, reverse=True)
        success_class = get_metric_class(success_rate, 0.95, 0.9)
        
        html_content += f"""
            <tr>
                <td>{result.benchmark_id}</td>
                <td class="{precision_class}">{precision:.3f}</td>
                <td class="{recall_class}">{recall:.3f}</td>
                <td class="{faithfulness_class}">{faithfulness:.3f}</td>
                <td class="{relevance_class}">{relevance:.3f}</td>
                <td class="{latency_class}">{latency:.1f}</td>
                <td class="{success_class}">{success_rate:.1%}</td>
            </tr>
        """
    
    html_content += """
        </table>
        
        <h2>Performance Analysis</h2>
    """
    
    # Add performance insights
    insights = generate_performance_insights(results, summary_stats)
    for insight in insights:
        html_content += f"<p>• {insight}</p>"
    
    # Add recommendations
    html_content += """
        <h2>Recommendations</h2>
    """
    
    recommendations = generate_recommendations(results, summary_stats)
    for rec in recommendations:
        html_content += f"<p>• {rec}</p>"
    
    html_content += """
        </body>
    </html>
    """
    
    # Save report
    with open(output_path, 'w') as f:
        f.write(html_content)
    
    print(f"Evaluation report saved to {output_path}")


def calculate_summary_statistics(results: List[BenchmarkResult]) -> Dict[str, float]:
    """Calculate summary statistics across all results"""
    precision_scores = [r.metrics.get('precision_at_5_mean', 0) for r in results]
    faithfulness_scores = [r.metrics.get('faithfulness_mean', 0) for r in results if r.metrics.get('faithfulness_mean', 0) > 0]
    latency_scores = [r.metrics.get('latency_p95', 0) for r in results]
    success_rates = [r.metrics.get('success_rate', 0) for r in results]
    
    return {
        'avg_precision': np.mean(precision_scores) if precision_scores else 0,
        'avg_faithfulness': np.mean(faithfulness_scores) if faithfulness_scores else 0,
        'avg_latency': np.mean(latency_scores) if latency_scores else 0,
        'avg_success_rate': np.mean(success_rates) if success_rates else 0
    }


def get_metric_class(value: float, good_threshold: float, 
                    warning_threshold: float, reverse: bool = False) -> str:
    """Get CSS class based on metric value and thresholds"""
    if reverse:
        if value <= good_threshold:
            return "metric-good"
        elif value <= warning_threshold:
            return "metric-warning"
        else:
            return "metric-poor"
    else:
        if value >= good_threshold:
            return "metric-good"
        elif value >= warning_threshold:
            return "metric-warning"
        else:
            return "metric-poor"


def generate_performance_insights(results: List[BenchmarkResult], 
                                summary_stats: Dict[str, float]) -> List[str]:
    """Generate performance insights from results"""
    insights = []
    
    # Precision analysis
    precision_scores = [r.metrics.get('precision_at_5_mean', 0) for r in results]
    if precision_scores:
        best_precision = max(precision_scores)
        worst_precision = min(precision_scores)
        
        if best_precision - worst_precision > 0.2:
            insights.append(f"Precision@5 varies significantly across benchmarks "
                          f"(range: {worst_precision:.3f} - {best_precision:.3f})")
    
    # Latency analysis
    latency_scores = [r.metrics.get('latency_p95', 0) for r in results]
    if latency_scores:
        avg_latency = summary_stats['avg_latency']
        if avg_latency > 1000:
            insights.append(f"High average latency detected ({avg_latency:.1f}ms). "
                          "Consider optimization strategies.")
        elif avg_latency < 100:
            insights.append(f"Excellent latency performance ({avg_latency:.1f}ms).")
    
    # Success rate analysis
    success_rates = [r.metrics.get('success_rate', 0) for r in results]
    if success_rates and min(success_rates) < 0.9:
        insights.append("Some benchmarks show low success rates. "
                       "Investigate error conditions and timeout settings.")
    
    return insights


def generate_recommendations(results: List[BenchmarkResult],
                           summary_stats: Dict[str, float]) -> List[str]:
    """Generate actionable recommendations based on results"""
    recommendations = []
    
    # Precision recommendations
    if summary_stats['avg_precision'] < 0.6:
        recommendations.append("Consider improving retrieval quality through "
                             "hybrid search, query expansion, or reranking.")
    
    # Faithfulness recommendations 
    if summary_stats['avg_faithfulness'] < 0.7 and summary_stats['avg_faithfulness'] > 0:
        recommendations.append("Faithfulness scores are below target. "
                             "Review generation prompts and context quality.")
    
    # Latency recommendations
    if summary_stats['avg_latency'] > 500:
        recommendations.append("Consider latency optimization through caching, "
                             "parallel processing, or model quantization.")
    
    # General recommendations
    recommendations.append("Run evaluations regularly to detect performance regressions.")
    recommendations.append("Consider A/B testing different system configurations.")
    
    return recommendations


def plot_regression_analysis(baseline_results: List[BenchmarkResult],
                           current_results: List[BenchmarkResult],
                           save_path: Optional[Path] = None) -> None:
    """
    Plot regression analysis comparing baseline vs current results.
    
    Args:
        baseline_results: Baseline benchmark results
        current_results: Current benchmark results to compare
        save_path: Path to save the figure
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()
    
    metrics = ['precision_at_5_mean', 'faithfulness_mean', 'latency_p95', 'success_rate']
    
    for i, metric in enumerate(metrics):
        ax = axes[i]
        
        baseline_vals = []
        current_vals = []
        benchmark_names = []
        
        # Match benchmarks between baseline and current
        baseline_dict = {r.benchmark_id: r for r in baseline_results}
        
        for result in current_results:
            if result.benchmark_id in baseline_dict:
                baseline_result = baseline_dict[result.benchmark_id]
                
                baseline_val = baseline_result.metrics.get(metric, 0)
                current_val = result.metrics.get(metric, 0)
                
                baseline_vals.append(baseline_val)
                current_vals.append(current_val)
                benchmark_names.append(result.benchmark_id)
        
        if baseline_vals and current_vals:
            x = np.arange(len(benchmark_names))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, baseline_vals, width, label='Baseline', alpha=0.7)
            bars2 = ax.bar(x + width/2, current_vals, width, label='Current', alpha=0.7)
            
            ax.set_xlabel('Benchmark')
            ax.set_ylabel(metric.replace('_', ' ').title())
            ax.set_title(f'{metric.replace("_", " ").title()} Comparison')
            ax.set_xticks(x)
            ax.set_xticklabels(benchmark_names, rotation=45, ha='right')
            ax.legend()
            
            # Add value labels
            for bars in [bars1, bars2]:
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:.3f}', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"Regression analysis plot saved to {save_path}")
    
    plt.show()