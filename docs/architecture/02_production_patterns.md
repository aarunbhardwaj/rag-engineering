# Production RAG Patterns

This document outlines enterprise-grade architectural patterns for production RAG systems, covering scalability, reliability, and operational considerations.

## Overview

Production RAG systems must handle:
- **High throughput**: Thousands of queries per second
- **Low latency**: Sub-200ms response times
- **High availability**: 99.9%+ uptime requirements
- **Multi-tenancy**: Isolated data and compute per customer
- **Observability**: Full request tracing and monitoring
- **Security**: Authentication, authorization, and data protection

## Core Production Architecture

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx/HAProxy]
    end
    
    subgraph "API Gateway"
        AG[API Gateway]
        Auth[Authentication]
        RateLimit[Rate Limiting]
    end
    
    subgraph "RAG Service Cluster"
        RAG1[RAG Service 1]
        RAG2[RAG Service 2]
        RAG3[RAG Service N]
    end
    
    subgraph "Vector Database Cluster"
        VDB1[(Qdrant Primary)]
        VDB2[(Qdrant Replica)]
        VDB3[(Qdrant Replica)]
    end
    
    subgraph "LLM Inference"
        LLM1[GPU Node 1]
        LLM2[GPU Node 2]
        LLM3[GPU Node N]
    end
    
    subgraph "Caching Layer"
        Redis[(Redis Cluster)]
        CDN[CDN/Edge Cache]
    end
    
    subgraph "Monitoring Stack"
        Metrics[(Prometheus)]
        Traces[(Jaeger)]
        Logs[(ELK Stack)]
        Dashboard[Grafana]
    end
    
    LB --> AG
    AG --> Auth
    AG --> RateLimit
    RateLimit --> RAG1
    RateLimit --> RAG2
    RateLimit --> RAG3
    
    RAG1 --> VDB1
    RAG2 --> VDB2
    RAG3 --> VDB3
    
    RAG1 --> LLM1
    RAG2 --> LLM2
    RAG3 --> LLM3
    
    RAG1 --> Redis
    RAG2 --> Redis
    RAG3 --> Redis
    
    RAG1 --> Metrics
    RAG1 --> Traces
    RAG1 --> Logs
```

## 1. Scalability Patterns

### Horizontal Scaling Architecture

```mermaid
graph TD
    subgraph "Traffic Distribution"
        Client[Client Request] --> LB[Load Balancer]
        LB --> Health{Health Check}
        Health -->|Healthy| Route[Route to Instance]
        Health -->|Unhealthy| Failover[Failover to Backup]
    end
    
    subgraph "Service Instances"
        Route --> Inst1[Instance 1]
        Route --> Inst2[Instance 2]
        Route --> Inst3[Instance N]
        Failover --> Backup[Backup Instance]
    end
    
    subgraph "Database Sharding"
        Inst1 --> Shard1[(Shard 1: Docs 1-10K)]
        Inst2 --> Shard2[(Shard 2: Docs 10K-20K)]
        Inst3 --> Shard3[(Shard N: Docs N*10K+)]
    end
```

### Auto-Scaling Configuration

| Metric | Scale Up Threshold | Scale Down Threshold | Cooldown |
|---|---|---|---|
| **CPU Usage** | > 70% for 2 min | < 30% for 5 min | 3 min |
| **Memory Usage** | > 80% for 1 min | < 40% for 5 min | 2 min |
| **Request Queue** | > 100 requests | < 10 requests | 1 min |
| **Response Latency** | > 500ms P95 | < 200ms P95 | 5 min |

### Implementation: Service Discovery

```python
@dataclass
class ServiceInstance:
    id: str
    host: str
    port: int
    health_endpoint: str
    load_score: float
    last_heartbeat: datetime

class ServiceDiscovery:
    def __init__(self, consul_client):
        self.consul = consul_client
        self.instances: Dict[str, ServiceInstance] = {}
        
    def register_instance(self, instance: ServiceInstance):
        """Register a new service instance"""
        self.consul.agent.service.register(
            name="rag-service",
            service_id=instance.id,
            address=instance.host,
            port=instance.port,
            check=Check.http(f"http://{instance.host}:{instance.port}/health", 10)
        )
        
    def get_healthy_instance(self) -> ServiceInstance:
        """Get least loaded healthy instance"""
        healthy_instances = [
            inst for inst in self.instances.values()
            if self.is_healthy(inst)
        ]
        
        if not healthy_instances:
            raise NoHealthyInstancesError()
            
        return min(healthy_instances, key=lambda x: x.load_score)
```

## 2. Reliability Patterns

### Circuit Breaker Pattern

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open : Failure threshold reached
    Open --> HalfOpen : Timeout expired
    HalfOpen --> Closed : Success
    HalfOpen --> Open : Failure
    
    note right of Closed
        Normal operation
        Failures < threshold
    end note
    
    note right of Open
        Failing fast
        No requests to service
    end note
    
    note right of HalfOpen
        Testing recovery
        Limited requests
    end note
```

### Implementation: Circuit Breaker

```python
class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, 
                 timeout: int = 60, success_threshold: int = 3):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.success_threshold = success_threshold
        
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"
        
    def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerOpenError()
                
        try:
            result = func(*args, **kwargs)
            self.on_success()
            return result
        except Exception as e:
            self.on_failure()
            raise
            
    def on_success(self):
        if self.state == "HALF_OPEN":
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = "CLOSED"
                self.failure_count = 0
                self.success_count = 0
        else:
            self.failure_count = 0
            
    def on_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
```

### Graceful Degradation Strategy

| Component Failure | Degradation Strategy | User Impact |
|---|---|---|
| **Primary Vector DB** | Switch to read replica | Slightly stale results |
| **LLM Service** | Use cached responses | No generation for new queries |
| **Embedding Service** | Use pre-computed embeddings | No new document indexing |
| **Graph DB** | Skip graph-based queries | No multi-hop reasoning |

## 3. Multi-Tenancy Architecture

### Tenant Isolation Patterns

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        API[Shared API Gateway]
        Auth[Tenant Authentication]
    end
    
    subgraph "Tenant A"
        RAGA[RAG Service A]
        VDA[(Vector DB A)]
        LLMA[LLM Pool A]
        CacheA[(Cache A)]
    end
    
    subgraph "Tenant B" 
        RAGB[RAG Service B]
        VDB[(Vector DB B)]
        LLMB[LLM Pool B]
        CacheB[(Cache B)]
    end
    
    subgraph "Shared Resources"
        Monitor[Monitoring]
        Logging[Centralized Logging]
        Backup[(Backup Storage)]
    end
    
    API --> Auth
    Auth --> RAGA
    Auth --> RAGB
    
    RAGA --> VDA
    RAGA --> LLMA
    RAGA --> CacheA
    
    RAGB --> VDB
    RAGB --> LLMB
    RAGB --> CacheB
    
    RAGA --> Monitor
    RAGB --> Monitor
    RAGA --> Logging
    RAGB --> Logging
```

### Tenant Configuration Management

```python
@dataclass
class TenantConfig:
    tenant_id: str
    vector_db_collection: str
    embedding_model: str
    llm_model: str
    rate_limits: Dict[str, int]
    feature_flags: Dict[str, bool]
    security_config: Dict[str, Any]
    
class MultiTenantRAG:
    def __init__(self):
        self.tenant_configs: Dict[str, TenantConfig] = {}
        self.tenant_resources: Dict[str, Any] = {}
        
    def get_tenant_service(self, tenant_id: str) -> RAGService:
        config = self.tenant_configs[tenant_id]
        
        if tenant_id not in self.tenant_resources:
            # Initialize tenant-specific resources
            vector_db = self.create_vector_db(config.vector_db_collection)
            llm_client = self.create_llm_client(config.llm_model)
            cache = self.create_cache(f"tenant:{tenant_id}")
            
            self.tenant_resources[tenant_id] = RAGService(
                vector_db=vector_db,
                llm_client=llm_client,
                cache=cache,
                config=config
            )
            
        return self.tenant_resources[tenant_id]
```

## 4. Caching Strategies

### Multi-Level Caching Architecture

```mermaid
graph LR
    subgraph "Caching Layers"
        L1[L1: In-Memory<br/>Response Cache]
        L2[L2: Redis<br/>Semantic Cache] 
        L3[L3: CDN<br/>Static Assets]
        L4[L4: Database<br/>Query Results]
    end
    
    Query --> L1
    L1 -->|Miss| L2
    L2 -->|Miss| L3
    L3 -->|Miss| L4
    L4 -->|Miss| Compute[Compute Result]
    
    Compute --> Store[Store in All Levels]
    Store --> Response
```

### Cache Invalidation Strategies

| Cache Type | TTL | Invalidation Trigger | Strategy |
|---|---|---|---|
| **Response Cache** | 1 hour | Document update | Tag-based invalidation |
| **Semantic Cache** | 24 hours | Embedding model change | Version-based invalidation |
| **Vector Cache** | 7 days | Index rebuild | Manual purge |
| **LLM Cache** | 48 hours | Model update | Graceful replacement |

### Implementation: Semantic Caching

```python
class SemanticCache:
    def __init__(self, redis_client, similarity_threshold: float = 0.95):
        self.redis = redis_client
        self.threshold = similarity_threshold
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
    async def get(self, query: str) -> Optional[str]:
        """Get cached response for semantically similar query"""
        query_embedding = self.encoder.encode([query])[0]
        
        # Get all cached query embeddings
        cached_items = await self.redis.hgetall("semantic_cache:embeddings")
        
        for cache_key, cached_embedding_bytes in cached_items.items():
            cached_embedding = np.frombuffer(cached_embedding_bytes, dtype=np.float32)
            
            similarity = np.dot(query_embedding, cached_embedding)
            if similarity >= self.threshold:
                response = await self.redis.get(f"semantic_cache:response:{cache_key}")
                if response:
                    return response.decode('utf-8')
                    
        return None
        
    async def set(self, query: str, response: str, ttl: int = 3600):
        """Cache query-response pair with semantic embedding"""
        cache_key = hashlib.md5(query.encode()).hexdigest()
        query_embedding = self.encoder.encode([query])[0]
        
        await self.redis.hset(
            "semantic_cache:embeddings", 
            cache_key, 
            query_embedding.tobytes()
        )
        
        await self.redis.setex(
            f"semantic_cache:response:{cache_key}",
            ttl,
            response
        )
```

## 5. Monitoring and Observability

### Metrics Collection Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App[RAG Application]
        Metrics[Metrics Collection]
        Traces[Distributed Tracing]
        Logs[Structured Logging]
    end
    
    subgraph "Collection Layer"
        Prometheus[(Prometheus)]
        Jaeger[(Jaeger)]
        ELK[(Elasticsearch)]
    end
    
    subgraph "Analysis Layer"
        Grafana[Grafana Dashboard]
        Alerts[Alert Manager]
        Kibana[Kibana Logs]
    end
    
    App --> Metrics
    App --> Traces
    App --> Logs
    
    Metrics --> Prometheus
    Traces --> Jaeger
    Logs --> ELK
    
    Prometheus --> Grafana
    Prometheus --> Alerts
    Jaeger --> Grafana
    ELK --> Kibana
```

### Key Performance Indicators (KPIs)

| Category | Metric | Target | Alert Threshold |
|---|---|---|---|
| **Availability** | Uptime | 99.9% | < 99.5% |
| **Latency** | P95 Response Time | < 200ms | > 500ms |
| **Throughput** | Requests/Second | 1000+ | < 500 |
| **Quality** | Retrieval Precision@5 | > 0.8 | < 0.6 |
| **Cost** | Cost per Query | < $0.001 | > $0.005 |

### Implementation: Distributed Tracing

```python
from opentelemetry import trace
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

class TracingRAGService:
    def __init__(self):
        # Configure tracing
        trace.set_tracer_provider(TracerProvider())
        tracer = trace.get_tracer(__name__)
        
        jaeger_exporter = JaegerExporter(
            agent_host_name="jaeger-agent",
            agent_port=6831,
        )
        
        span_processor = BatchSpanProcessor(jaeger_exporter)
        trace.get_tracer_provider().add_span_processor(span_processor)
        
        self.tracer = tracer
        
    @trace_method
    async def retrieve_and_generate(self, query: str, tenant_id: str) -> str:
        with self.tracer.start_as_current_span("rag_request") as span:
            span.set_attribute("tenant_id", tenant_id)
            span.set_attribute("query_length", len(query))
            
            # Retrieval phase
            with self.tracer.start_as_current_span("retrieval") as retrieval_span:
                documents = await self.retrieve(query, tenant_id)
                retrieval_span.set_attribute("documents_found", len(documents))
                
            # Generation phase
            with self.tracer.start_as_current_span("generation") as gen_span:
                response = await self.generate(query, documents)
                gen_span.set_attribute("response_length", len(response))
                
            span.set_attribute("total_latency_ms", span.end_time - span.start_time)
            return response
```

## 6. Security Patterns

### Authentication and Authorization

```mermaid
sequenceDiagram
    participant C as Client
    participant AG as API Gateway
    participant Auth as Auth Service
    participant RAG as RAG Service
    participant VDB as Vector DB
    
    C->>AG: Request + API Key
    AG->>Auth: Validate API Key
    Auth->>Auth: Check rate limits
    Auth->>Auth: Verify permissions
    Auth-->>AG: Token + Tenant Info
    AG->>RAG: Request + Tenant Context
    RAG->>VDB: Query with tenant filter
    VDB-->>RAG: Filtered results
    RAG-->>AG: Response
    AG-->>C: Response + Usage metrics
```

### Data Protection Patterns

| Layer | Protection Method | Implementation |
|---|---|---|
| **Transport** | TLS 1.3 encryption | Certificate-based HTTPS |
| **Storage** | AES-256 encryption | Encrypted vector embeddings |
| **Memory** | Secure deletion | Zero memory after use |
| **Audit** | Request logging | Immutable audit trail |

### Implementation: Secure Multi-Tenant Access

```python
class SecureRAGService:
    def __init__(self, crypto_service: CryptoService):
        self.crypto = crypto_service
        
    async def retrieve(self, query: str, tenant_context: TenantContext) -> List[Document]:
        # Encrypt query for logging
        encrypted_query = self.crypto.encrypt(query, tenant_context.encryption_key)
        
        # Add tenant filter to vector search
        tenant_filter = {
            "tenant_id": tenant_context.tenant_id,
            "access_level": {"$lte": tenant_context.max_access_level}
        }
        
        # Perform retrieval with tenant isolation
        results = await self.vector_db.search(
            query_embedding=self.encode_query(query),
            filters=tenant_filter,
            limit=10
        )
        
        # Decrypt and filter results based on user permissions
        filtered_results = []
        for doc in results:
            if self.has_permission(tenant_context.user_id, doc.resource_id):
                decrypted_content = self.crypto.decrypt(
                    doc.encrypted_content, 
                    tenant_context.encryption_key
                )
                filtered_results.append(doc.with_content(decrypted_content))
                
        return filtered_results
```

## 7. Deployment Patterns

### Blue-Green Deployment

```mermaid
graph TB
    subgraph "Production Traffic"
        LB[Load Balancer]
        Router[Traffic Router]
    end
    
    subgraph "Blue Environment (Current)"
        BlueRAG[RAG Service Blue]
        BlueVDB[(Vector DB Blue)]
        BlueLLM[LLM Blue]
    end
    
    subgraph "Green Environment (New)"
        GreenRAG[RAG Service Green]
        GreenVDB[(Vector DB Green)]
        GreenLLM[LLM Green]
    end
    
    LB --> Router
    Router -->|100% Traffic| BlueRAG
    Router -.->|0% Traffic| GreenRAG
    
    BlueRAG --> BlueVDB
    BlueRAG --> BlueLLM
    
    GreenRAG --> GreenVDB
    GreenRAG --> GreenLLM
```

### Canary Deployment Strategy

| Phase | Traffic Split | Duration | Success Criteria |
|---|---|---|---|
| **Initial** | 95% old, 5% new | 30 minutes | No error rate increase |
| **Ramp Up** | 90% old, 10% new | 1 hour | Latency within SLA |
| **Validation** | 80% old, 20% new | 2 hours | Quality metrics stable |
| **Full Rollout** | 0% old, 100% new | Complete | All KPIs met |

### Infrastructure as Code

```yaml
# kubernetes/rag-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-service
  labels:
    app: rag-service
    version: v1.0.0
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  selector:
    matchLabels:
      app: rag-service
  template:
    metadata:
      labels:
        app: rag-service
    spec:
      containers:
      - name: rag-service
        image: rag-service:v1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: VECTOR_DB_URL
          valueFrom:
            secretKeyRef:
              name: rag-secrets
              key: vector-db-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi" 
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

## Next Steps

These production patterns enable:

1. **Enterprise Integration**: SSO, RBAC, compliance frameworks
2. **Advanced Observability**: Custom metrics, anomaly detection, predictive scaling
3. **Cost Optimization**: Resource scheduling, usage analytics, cost allocation
4. **Disaster Recovery**: Cross-region replication, backup strategies, incident response

Each pattern can be implemented incrementally, allowing for gradual production readiness while maintaining system stability and performance.