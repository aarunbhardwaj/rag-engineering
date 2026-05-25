"""
RAG System Monitoring Dashboard

Comprehensive monitoring dashboard for production RAG systems with real-time
metrics, alerting, and performance analysis.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import asyncio
import aiohttp
import json
from dataclasses import dataclass, field
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SystemMetrics:
    """System-wide metrics for RAG services"""
    timestamp: datetime
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_response_time_ms: float = 0.0
    p95_response_time_ms: float = 0.0
    p99_response_time_ms: float = 0.0
    active_connections: int = 0
    cpu_usage_percent: float = 0.0
    memory_usage_percent: float = 0.0
    disk_usage_percent: float = 0.0
    cache_hit_rate: float = 0.0
    
@dataclass
class ServiceHealth:
    """Health status for individual services"""
    service_name: str
    status: str  # healthy, degraded, unhealthy, down
    response_time_ms: float
    cpu_usage: float
    memory_usage: float
    error_rate: float
    last_checked: datetime
    
@dataclass 
class QueryMetrics:
    """Metrics for individual queries"""
    query_id: str
    query_text: str
    response_time_ms: float
    success: bool
    node_id: str
    shard_id: Optional[int]
    num_results: int
    timestamp: datetime

class MetricsCollector:
    """Collects metrics from various RAG system components"""
    
    def __init__(self, prometheus_url: str = "http://localhost:9090"):
        self.prometheus_url = prometheus_url
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_system_metrics(self) -> SystemMetrics:
        """Fetch current system metrics"""
        try:
            # In a real implementation, these would be Prometheus queries
            # For demo, we'll simulate realistic metrics
            now = datetime.now()
            
            base_requests = 1000 + np.random.randint(-100, 100)
            error_rate = np.random.uniform(0.01, 0.05)
            
            return SystemMetrics(
                timestamp=now,
                total_requests=base_requests,
                successful_requests=int(base_requests * (1 - error_rate)),
                failed_requests=int(base_requests * error_rate),
                avg_response_time_ms=np.random.uniform(150, 300),
                p95_response_time_ms=np.random.uniform(400, 800),
                p99_response_time_ms=np.random.uniform(800, 1500),
                active_connections=np.random.randint(50, 200),
                cpu_usage_percent=np.random.uniform(30, 80),
                memory_usage_percent=np.random.uniform(40, 85),
                disk_usage_percent=np.random.uniform(20, 60),
                cache_hit_rate=np.random.uniform(0.75, 0.95)
            )
        except Exception as e:
            logger.error(f"Failed to fetch system metrics: {e}")
            return SystemMetrics(timestamp=datetime.now())
    
    async def get_service_health(self) -> List[ServiceHealth]:
        """Fetch health status for all services"""
        services = ["rag-service-1", "rag-service-2", "rag-service-3", "qdrant-1", "qdrant-2", "redis"]
        health_status = []
        
        for service in services:
            # Simulate varying health conditions
            base_health = np.random.choice(
                ["healthy", "degraded", "unhealthy"], 
                p=[0.8, 0.15, 0.05]
            )
            
            if "qdrant" in service:
                cpu_range = (20, 60)
                memory_range = (40, 70)
            elif "redis" in service:
                cpu_range = (10, 30)
                memory_range = (30, 50)
            else:  # RAG services
                cpu_range = (40, 80)
                memory_range = (50, 85)
            
            health = ServiceHealth(
                service_name=service,
                status=base_health,
                response_time_ms=np.random.uniform(50, 200) if base_health == "healthy" else np.random.uniform(200, 1000),
                cpu_usage=np.random.uniform(*cpu_range),
                memory_usage=np.random.uniform(*memory_range),
                error_rate=np.random.uniform(0.001, 0.01) if base_health == "healthy" else np.random.uniform(0.05, 0.2),
                last_checked=datetime.now()
            )
            health_status.append(health)
            
        return health_status
    
    async def get_recent_queries(self, limit: int = 100) -> List[QueryMetrics]:
        """Fetch recent query metrics"""
        queries = []
        base_time = datetime.now()
        
        query_templates = [
            "anomaly detection algorithms",
            "data connector configuration", 
            "dashboard export issues",
            "API authentication methods",
            "performance monitoring",
            "error troubleshooting"
        ]
        
        for i in range(limit):
            query_time = base_time - timedelta(minutes=np.random.randint(0, 60))
            is_success = np.random.random() > 0.05  # 5% failure rate
            
            query = QueryMetrics(
                query_id=f"query_{i:04d}",
                query_text=np.random.choice(query_templates),
                response_time_ms=np.random.uniform(100, 500) if is_success else np.random.uniform(1000, 5000),
                success=is_success,
                node_id=f"rag-service-{np.random.randint(1, 4)}",
                shard_id=np.random.choice([None, 0, 1, 2]),
                num_results=np.random.randint(3, 10) if is_success else 0,
                timestamp=query_time
            )
            queries.append(query)
            
        return sorted(queries, key=lambda q: q.timestamp, reverse=True)

def create_system_overview(metrics: SystemMetrics) -> go.Figure:
    """Create system overview dashboard"""
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=3,
        subplot_titles=(
            'Request Volume', 'Response Time Distribution',
            'Success Rate', 'Resource Usage',
            'Cache Performance', 'Active Connections'
        ),
        specs=[
            [{"type": "scatter"}, {"type": "histogram"}, {"type": "pie"}],
            [{"type": "bar"}, {"type": "scatter"}, {"type": "indicator"}]
        ]
    )
    
    # 1. Request Volume (simulate time series)
    times = [datetime.now() - timedelta(minutes=i) for i in range(60, 0, -1)]
    volumes = [metrics.total_requests + np.random.randint(-50, 50) for _ in times]
    
    fig.add_trace(
        go.Scatter(x=times, y=volumes, mode='lines+markers', name='Requests/min'),
        row=1, col=1
    )
    
    # 2. Response Time Distribution
    response_times = np.random.normal(metrics.avg_response_time_ms, 50, 1000)
    fig.add_trace(
        go.Histogram(x=response_times, nbinsx=30, name='Response Time (ms)'),
        row=1, col=2
    )
    
    # 3. Success Rate
    fig.add_trace(
        go.Pie(
            labels=['Successful', 'Failed'], 
            values=[metrics.successful_requests, metrics.failed_requests],
            marker_colors=['#2E8B57', '#DC143C']
        ),
        row=1, col=3
    )
    
    # 4. Resource Usage
    resources = ['CPU', 'Memory', 'Disk']
    usage = [metrics.cpu_usage_percent, metrics.memory_usage_percent, metrics.disk_usage_percent]
    colors = ['#FF6B6B' if u > 80 else '#4ECDC4' if u > 60 else '#45B7D1' for u in usage]
    
    fig.add_trace(
        go.Bar(x=resources, y=usage, marker_color=colors, name='Usage %'),
        row=2, col=1
    )
    
    # 5. Cache Performance
    cache_times = [datetime.now() - timedelta(minutes=i) for i in range(30, 0, -1)]
    cache_rates = [metrics.cache_hit_rate + np.random.uniform(-0.05, 0.05) for _ in cache_times]
    
    fig.add_trace(
        go.Scatter(x=cache_times, y=cache_rates, mode='lines+markers', 
                  name='Cache Hit Rate', marker_color='#9B59B6'),
        row=2, col=2
    )
    
    # 6. Active Connections Gauge
    fig.add_trace(
        go.Indicator(
            mode="gauge+number+delta",
            value=metrics.active_connections,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Active Connections"},
            delta={'reference': 100},
            gauge={
                'axis': {'range': [None, 500]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 200], 'color': "lightgray"},
                    {'range': [200, 400], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 450
                }
            }
        ),
        row=2, col=3
    )
    
    fig.update_layout(
        title="RAG System Overview Dashboard",
        showlegend=False,
        height=800
    )
    
    return fig

def create_service_health_dashboard(services: List[ServiceHealth]) -> go.Figure:
    """Create service health monitoring dashboard"""
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Service Status', 'Response Times',
            'Resource Usage', 'Error Rates'
        ),
        specs=[
            [{"type": "bar"}, {"type": "bar"}],
            [{"type": "scatter"}, {"type": "bar"}]
        ]
    )
    
    service_names = [s.service_name for s in services]
    
    # 1. Service Status
    status_colors = {
        'healthy': '#2E8B57',
        'degraded': '#FF8C00', 
        'unhealthy': '#DC143C',
        'down': '#696969'
    }
    
    status_counts = {}
    for service in services:
        status_counts[service.status] = status_counts.get(service.status, 0) + 1
    
    fig.add_trace(
        go.Bar(
            x=list(status_counts.keys()),
            y=list(status_counts.values()),
            marker_color=[status_colors[status] for status in status_counts.keys()],
            name='Service Count'
        ),
        row=1, col=1
    )
    
    # 2. Response Times
    response_times = [s.response_time_ms for s in services]
    colors = ['#DC143C' if rt > 500 else '#FF8C00' if rt > 200 else '#2E8B57' for rt in response_times]
    
    fig.add_trace(
        go.Bar(
            x=service_names,
            y=response_times,
            marker_color=colors,
            name='Response Time (ms)'
        ),
        row=1, col=2
    )
    
    # 3. Resource Usage Scatter
    cpu_usage = [s.cpu_usage for s in services]
    memory_usage = [s.memory_usage for s in services]
    
    fig.add_trace(
        go.Scatter(
            x=cpu_usage,
            y=memory_usage,
            mode='markers+text',
            text=service_names,
            textposition='top center',
            marker=dict(size=12, opacity=0.7),
            name='CPU vs Memory'
        ),
        row=2, col=1
    )
    
    # 4. Error Rates
    error_rates = [s.error_rate * 100 for s in services]  # Convert to percentage
    colors = ['#DC143C' if er > 5 else '#FF8C00' if er > 1 else '#2E8B57' for er in error_rates]
    
    fig.add_trace(
        go.Bar(
            x=service_names,
            y=error_rates,
            marker_color=colors,
            name='Error Rate (%)'
        ),
        row=2, col=2
    )
    
    fig.update_layout(
        title="Service Health Dashboard",
        showlegend=False,
        height=700
    )
    
    # Update axes labels
    fig.update_xaxes(title_text="Status", row=1, col=1)
    fig.update_xaxes(title_text="Service", row=1, col=2, tickangle=45)
    fig.update_xaxes(title_text="CPU Usage (%)", row=2, col=1)
    fig.update_xaxes(title_text="Service", row=2, col=2, tickangle=45)
    
    fig.update_yaxes(title_text="Count", row=1, col=1)
    fig.update_yaxes(title_text="Response Time (ms)", row=1, col=2)
    fig.update_yaxes(title_text="Memory Usage (%)", row=2, col=1)
    fig.update_yaxes(title_text="Error Rate (%)", row=2, col=2)
    
    return fig

def create_query_analysis_dashboard(queries: List[QueryMetrics]) -> go.Figure:
    """Create query analysis and performance dashboard"""
    
    if not queries:
        return go.Figure().add_annotation(text="No query data available", 
                                        xref="paper", yref="paper", 
                                        x=0.5, y=0.5, showarrow=False)
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Query Success Rate Over Time', 'Response Time Distribution',
            'Queries by Node', 'Recent Query Performance'
        ),
        specs=[
            [{"type": "scatter"}, {"type": "histogram"}],
            [{"type": "bar"}, {"type": "scatter"}]
        ]
    )
    
    # Prepare data
    df = pd.DataFrame([
        {
            'timestamp': q.timestamp,
            'success': q.success,
            'response_time_ms': q.response_time_ms,
            'node_id': q.node_id,
            'query_text': q.query_text[:30] + '...' if len(q.query_text) > 30 else q.query_text
        }
        for q in queries
    ])
    
    # 1. Success Rate Over Time
    df_resampled = df.set_index('timestamp').resample('5T').agg({
        'success': ['sum', 'count']
    }).fillna(0)
    
    df_resampled.columns = ['successful', 'total']
    df_resampled['success_rate'] = df_resampled['successful'] / df_resampled['total'].replace(0, 1)
    
    fig.add_trace(
        go.Scatter(
            x=df_resampled.index,
            y=df_resampled['success_rate'] * 100,
            mode='lines+markers',
            name='Success Rate (%)',
            line=dict(color='#2E8B57', width=2)
        ),
        row=1, col=1
    )
    
    # 2. Response Time Distribution
    successful_queries = df[df['success'] == True]
    if not successful_queries.empty:
        fig.add_trace(
            go.Histogram(
                x=successful_queries['response_time_ms'],
                nbinsx=30,
                name='Response Time Distribution',
                marker_color='#4ECDC4'
            ),
            row=1, col=2
        )
    
    # 3. Queries by Node
    node_counts = df['node_id'].value_counts()
    node_success_rates = df.groupby('node_id')['success'].mean() * 100
    
    fig.add_trace(
        go.Bar(
            x=node_counts.index,
            y=node_counts.values,
            name='Query Count',
            marker_color=[
                '#2E8B57' if node_success_rates[node] > 95 else 
                '#FF8C00' if node_success_rates[node] > 90 else '#DC143C' 
                for node in node_counts.index
            ]
        ),
        row=2, col=1
    )
    
    # 4. Recent Query Performance (last 20 queries)\n    recent_queries = df.head(20).copy()\n    recent_queries = recent_queries.sort_values('timestamp')\n    \n    colors = ['#2E8B57' if success else '#DC143C' for success in recent_queries['success']]\n    \n    fig.add_trace(\n        go.Scatter(\n            x=list(range(len(recent_queries))),\n            y=recent_queries['response_time_ms'],\n            mode='markers+text',\n            text=recent_queries['query_text'],\n            textposition='top center',\n            marker=dict(color=colors, size=8),\n            name='Recent Queries'\n        ),\n        row=2, col=2\n    )\n    \n    fig.update_layout(\n        title=\"Query Analysis Dashboard\",\n        showlegend=False,\n        height=700\n    )\n    \n    # Update axes\n    fig.update_xaxes(title_text=\"Time\", row=1, col=1)\n    fig.update_xaxes(title_text=\"Response Time (ms)\", row=1, col=2)\n    fig.update_xaxes(title_text=\"Node ID\", row=2, col=1)\n    fig.update_xaxes(title_text=\"Query Index\", row=2, col=2)\n    \n    fig.update_yaxes(title_text=\"Success Rate (%)\", row=1, col=1)\n    fig.update_yaxes(title_text=\"Frequency\", row=1, col=2)\n    fig.update_yaxes(title_text=\"Query Count\", row=2, col=1)\n    fig.update_yaxes(title_text=\"Response Time (ms)\", row=2, col=2)\n    \n    return fig\n\ndef create_alerting_dashboard(services: List[ServiceHealth], \n                            metrics: SystemMetrics) -> Dict[str, Any]:\n    \"\"\"Create alerting and incident management dashboard\"\"\"\n    \n    alerts = []\n    \n    # Check system-level alerts\n    if metrics.p95_response_time_ms > 1000:\n        alerts.append({\n            'severity': 'critical',\n            'component': 'System',\n            'message': f'High P95 response time: {metrics.p95_response_time_ms:.1f}ms',\n            'threshold': '1000ms',\n            'current_value': f'{metrics.p95_response_time_ms:.1f}ms'\n        })\n    \n    success_rate = metrics.successful_requests / max(metrics.total_requests, 1)\n    if success_rate < 0.95:\n        alerts.append({\n            'severity': 'warning',\n            'component': 'System',\n            'message': f'Low success rate: {success_rate:.1%}',\n            'threshold': '95%',\n            'current_value': f'{success_rate:.1%}'\n        })\n    \n    if metrics.cpu_usage_percent > 85:\n        alerts.append({\n            'severity': 'warning',\n            'component': 'System',\n            'message': f'High CPU usage: {metrics.cpu_usage_percent:.1f}%',\n            'threshold': '85%',\n            'current_value': f'{metrics.cpu_usage_percent:.1f}%'\n        })\n    \n    # Check service-level alerts\n    for service in services:\n        if service.status in ['unhealthy', 'down']:\n            alerts.append({\n                'severity': 'critical',\n                'component': service.service_name,\n                'message': f'Service status: {service.status}',\n                'threshold': 'healthy',\n                'current_value': service.status\n            })\n        \n        if service.error_rate > 0.1:\n            alerts.append({\n                'severity': 'warning',\n                'component': service.service_name,\n                'message': f'High error rate: {service.error_rate:.1%}',\n                'threshold': '10%',\n                'current_value': f'{service.error_rate:.1%}'\n            })\n        \n        if service.response_time_ms > 2000:\n            alerts.append({\n                'severity': 'warning',\n                'component': service.service_name,\n                'message': f'High response time: {service.response_time_ms:.1f}ms',\n                'threshold': '2000ms',\n                'current_value': f'{service.response_time_ms:.1f}ms'\n            })\n    \n    # Calculate system health score\n    health_factors = {\n        'response_time': min(1.0, 500 / max(metrics.avg_response_time_ms, 1)),\n        'success_rate': success_rate,\n        'resource_usage': 1.0 - (max(metrics.cpu_usage_percent, metrics.memory_usage_percent) / 100),\n        'service_health': len([s for s in services if s.status == 'healthy']) / len(services)\n    }\n    \n    overall_health = sum(health_factors.values()) / len(health_factors) * 100\n    \n    return {\n        'alerts': alerts,\n        'health_score': overall_health,\n        'health_factors': health_factors,\n        'critical_alerts': len([a for a in alerts if a['severity'] == 'critical']),\n        'warning_alerts': len([a for a in alerts if a['severity'] == 'warning'])\n    }\n\ndef main():\n    \"\"\"Main Streamlit dashboard application\"\"\"\n    \n    st.set_page_config(\n        page_title=\"RAG System Monitoring\",\n        page_icon=\"🔍\",\n        layout=\"wide\",\n        initial_sidebar_state=\"expanded\"\n    )\n    \n    st.title(\"🔍 RAG System Monitoring Dashboard\")\n    st.markdown(\"Real-time monitoring and performance analysis for production RAG systems\")\n    \n    # Sidebar configuration\n    st.sidebar.header(\"Dashboard Configuration\")\n    auto_refresh = st.sidebar.checkbox(\"Auto Refresh (30s)\", value=True)\n    refresh_interval = st.sidebar.slider(\"Refresh Interval (seconds)\", 5, 300, 30)\n    \n    # Data source configuration\n    st.sidebar.subheader(\"Data Sources\")\n    prometheus_url = st.sidebar.text_input(\"Prometheus URL\", \"http://localhost:9090\")\n    \n    # Dashboard tabs\n    tab1, tab2, tab3, tab4 = st.tabs([\"📊 System Overview\", \"🏥 Service Health\", \"🔍 Query Analysis\", \"🚨 Alerts\"])\n    \n    # Initialize metrics collector\n    if 'metrics_collector' not in st.session_state:\n        st.session_state.metrics_collector = MetricsCollector(prometheus_url)\n    \n    # Auto-refresh logic\n    if auto_refresh:\n        time.sleep(1)  # Small delay to prevent too frequent updates\n    \n    try:\n        # Fetch data (in a real app, this would be async)\n        with st.spinner(\"Loading metrics...\"):\n            # Simulate async calls with time delays\n            time.sleep(0.1)  # Simulate network delay\n            \n            # Generate sample data (in production, these would be real API calls)\n            collector = st.session_state.metrics_collector\n            \n            # Use asyncio.run for demonstration (in real Streamlit, you'd use st.session_state caching)\n            metrics = asyncio.run(collector.get_system_metrics())\n            services = asyncio.run(collector.get_service_health())\n            queries = asyncio.run(collector.get_recent_queries(100))\n            \n        # Tab 1: System Overview\n        with tab1:\n            st.header(\"📊 System Overview\")\n            \n            # Key metrics row\n            col1, col2, col3, col4, col5 = st.columns(5)\n            \n            with col1:\n                st.metric(\n                    \"Total Requests\",\n                    f\"{metrics.total_requests:,}\",\n                    delta=f\"+{np.random.randint(10, 50)}\",\n                    delta_color=\"normal\"\n                )\n            \n            with col2:\n                success_rate = metrics.successful_requests / max(metrics.total_requests, 1) * 100\n                st.metric(\n                    \"Success Rate\",\n                    f\"{success_rate:.1f}%\",\n                    delta=f\"{np.random.uniform(-0.5, 0.5):+.1f}%\"\n                )\n            \n            with col3:\n                st.metric(\n                    \"Avg Response Time\",\n                    f\"{metrics.avg_response_time_ms:.0f}ms\",\n                    delta=f\"{np.random.randint(-20, 20):+d}ms\"\n                )\n            \n            with col4:\n                st.metric(\n                    \"Active Connections\",\n                    f\"{metrics.active_connections}\",\n                    delta=f\"{np.random.randint(-5, 15):+d}\"\n                )\n            \n            with col5:\n                st.metric(\n                    \"Cache Hit Rate\",\n                    f\"{metrics.cache_hit_rate:.1%}\",\n                    delta=f\"{np.random.uniform(-0.02, 0.01):+.1%}\"\n                )\n            \n            # System overview charts\n            fig_overview = create_system_overview(metrics)\n            st.plotly_chart(fig_overview, use_container_width=True)\n        \n        # Tab 2: Service Health\n        with tab2:\n            st.header(\"🏥 Service Health\")\n            \n            # Health summary\n            healthy_services = len([s for s in services if s.status == 'healthy'])\n            total_services = len(services)\n            \n            col1, col2, col3 = st.columns(3)\n            with col1:\n                st.metric(\"Healthy Services\", f\"{healthy_services}/{total_services}\")\n            with col2:\n                avg_response_time = np.mean([s.response_time_ms for s in services])\n                st.metric(\"Avg Response Time\", f\"{avg_response_time:.0f}ms\")\n            with col3:\n                avg_error_rate = np.mean([s.error_rate for s in services])\n                st.metric(\"Avg Error Rate\", f\"{avg_error_rate:.2%}\")\n            \n            # Service health charts\n            fig_health = create_service_health_dashboard(services)\n            st.plotly_chart(fig_health, use_container_width=True)\n            \n            # Service details table\n            st.subheader(\"Service Details\")\n            service_df = pd.DataFrame([\n                {\n                    'Service': s.service_name,\n                    'Status': s.status,\n                    'Response Time (ms)': f\"{s.response_time_ms:.1f}\",\n                    'CPU (%)': f\"{s.cpu_usage:.1f}\",\n                    'Memory (%)': f\"{s.memory_usage:.1f}\",\n                    'Error Rate (%)': f\"{s.error_rate:.2%}\",\n                    'Last Checked': s.last_checked.strftime('%H:%M:%S')\n                }\n                for s in services\n            ])\n            \n            # Color code the status column\n            def color_status(val):\n                color_map = {\n                    'healthy': 'background-color: #d4edda',\n                    'degraded': 'background-color: #fff3cd', \n                    'unhealthy': 'background-color: #f8d7da',\n                    'down': 'background-color: #e2e3e5'\n                }\n                return color_map.get(val, '')\n            \n            styled_df = service_df.style.applymap(color_status, subset=['Status'])\n            st.dataframe(styled_df, use_container_width=True)\n        \n        # Tab 3: Query Analysis\n        with tab3:\n            st.header(\"🔍 Query Analysis\")\n            \n            if queries:\n                # Query metrics\n                successful_queries = [q for q in queries if q.success]\n                failed_queries = [q for q in queries if not q.success]\n                \n                col1, col2, col3, col4 = st.columns(4)\n                with col1:\n                    st.metric(\"Total Queries\", len(queries))\n                with col2:\n                    st.metric(\"Successful\", len(successful_queries))\n                with col3:\n                    st.metric(\"Failed\", len(failed_queries))\n                with col4:\n                    if successful_queries:\n                        avg_response_time = np.mean([q.response_time_ms for q in successful_queries])\n                        st.metric(\"Avg Response Time\", f\"{avg_response_time:.0f}ms\")\n                \n                # Query analysis charts\n                fig_queries = create_query_analysis_dashboard(queries)\n                st.plotly_chart(fig_queries, use_container_width=True)\n                \n                # Recent failed queries\n                if failed_queries:\n                    st.subheader(\"Recent Failed Queries\")\n                    failed_df = pd.DataFrame([\n                        {\n                            'Time': q.timestamp.strftime('%H:%M:%S'),\n                            'Query': q.query_text[:50] + '...' if len(q.query_text) > 50 else q.query_text,\n                            'Node': q.node_id,\n                            'Response Time (ms)': f\"{q.response_time_ms:.0f}\"\n                        }\n                        for q in failed_queries[:10]\n                    ])\n                    st.dataframe(failed_df, use_container_width=True)\n            else:\n                st.info(\"No query data available\")\n        \n        # Tab 4: Alerts\n        with tab4:\n            st.header(\"🚨 Alerts & Incidents\")\n            \n            # Generate alerts\n            alert_data = create_alerting_dashboard(services, metrics)\n            \n            # Health score\n            health_score = alert_data['health_score']\n            health_color = \"🟢\" if health_score > 90 else \"🟡\" if health_score > 75 else \"🔴\"\n            \n            st.metric(\n                \"Overall System Health\", \n                f\"{health_score:.1f}% {health_color}\",\n                delta=f\"{np.random.uniform(-2, 2):+.1f}%\"\n            )\n            \n            # Alert summary\n            col1, col2, col3 = st.columns(3)\n            with col1:\n                st.metric(\"Critical Alerts\", alert_data['critical_alerts'], delta_color=\"inverse\")\n            with col2:\n                st.metric(\"Warning Alerts\", alert_data['warning_alerts'], delta_color=\"inverse\")\n            with col3:\n                total_alerts = len(alert_data['alerts'])\n                st.metric(\"Total Alerts\", total_alerts, delta_color=\"inverse\")\n            \n            # Active alerts\n            if alert_data['alerts']:\n                st.subheader(\"Active Alerts\")\n                \n                for alert in alert_data['alerts']:\n                    severity_icon = \"🔴\" if alert['severity'] == 'critical' else \"🟡\"\n                    \n                    with st.expander(f\"{severity_icon} {alert['component']} - {alert['message']}\"):\n                        col1, col2 = st.columns(2)\n                        with col1:\n                            st.write(f\"**Threshold:** {alert['threshold']}\")\n                        with col2:\n                            st.write(f\"**Current Value:** {alert['current_value']}\")\n                        \n                        st.write(f\"**Severity:** {alert['severity'].title()}\")\n                        st.write(f\"**Component:** {alert['component']}\")\n            else:\n                st.success(\"🎉 No active alerts - All systems operating normally!\")\n            \n            # Health factors breakdown\n            st.subheader(\"Health Factors\")\n            health_df = pd.DataFrame([\n                {'Factor': factor.replace('_', ' ').title(), 'Score': f\"{score:.1%}\"}\n                for factor, score in alert_data['health_factors'].items()\n            ])\n            st.dataframe(health_df, use_container_width=True)\n    \n    except Exception as e:\n        st.error(f\"Error loading dashboard: {e}\")\n        st.exception(e)\n    \n    # Footer\n    st.markdown(\"---\")\n    st.markdown(\n        \"**RAG System Monitoring Dashboard** | \"\n        f\"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | \"\n        \"Auto-refresh: \" + (\"✅ Enabled\" if auto_refresh else \"❌ Disabled\")\n    )\n    \n    # Auto-refresh\n    if auto_refresh:\n        time.sleep(refresh_interval)\n        st.rerun()\n\nif __name__ == \"__main__\":\n    main()