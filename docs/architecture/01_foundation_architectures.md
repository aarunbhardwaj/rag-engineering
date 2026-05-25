# Foundation Architectures (Notebooks 1-4)

This document outlines the core architectural patterns for basic RAG systems, serving as the foundation for more advanced implementations.

## 1. Naive RAG Architecture

### Overview
The simplest RAG architecture: document embedding → vector search → context generation.

### System Architecture

```mermaid
graph TD
    User[User Query] --> Embed[Query Embedding]
    Embed --> VectorDB[(Vector Database)]
    VectorDB --> TopK[Top-K Documents]
    TopK --> Context[Context Assembly]
    Context --> LLM[Language Model]
    LLM --> Response[Generated Response]
    
    Docs[Document Corpus] --> DocEmbed[Document Embedding]
    DocEmbed --> VectorDB
    
    style User fill:#e1f5fe
    style Response fill:#e8f5e8
    style VectorDB fill:#fff3e0
```

### Component Specifications

#### Vector Database
- **Technology**: FAISS IndexFlatIP for exact search
- **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions)
- **Distance Metric**: Cosine similarity (L2-normalized vectors)
- **Index Type**: Flat index for small-scale (<1M documents)

#### Failure Modes & Mitigations

| Failure Mode | Cause | Impact | Mitigation |
|---|---|---|---|
| **Exact-match misses** | Dense embeddings poor at literal matches | Error codes, IDs not retrieved | Add BM25 hybrid search |
| **Semantic drift** | Query-document vocabulary mismatch | Low relevance scores | Query expansion/rewriting |
| **Context overflow** | Retrieved docs exceed LLM context | Truncated or missing info | Context compression/ranking |

### Performance Profile

```mermaid
graph LR
    subgraph Latency["Latency Breakdown (ms)"]
        A[Query Embed: 10ms]
        B[Vector Search: 5ms]
        C[Context Assembly: 2ms]
        D[LLM Generation: 800ms]
    end
    
    subgraph Memory["Memory Usage"]
        E[Embeddings: 36 × 384 × 4B = 55KB]
        F[FAISS Index: ~100KB]
        G[Model Weights: ~90MB]
    end
```

### Implementation Pattern

```python
class NaiveRAG:
    def __init__(self, embedding_model: str, vector_db: VectorDB):
        self.encoder = SentenceTransformer(embedding_model)
        self.vector_db = vector_db
        
    def retrieve(self, query: str, k: int = 5) -> List[Document]:
        query_embedding = self.encoder.encode([query])
        results = self.vector_db.search(query_embedding, k)
        return results
        
    def generate(self, query: str, context: str) -> str:
        prompt = f"Context: {context}\n\nQuery: {query}\n\nAnswer:"
        return self.llm.generate(prompt)
```

---

## 2. Chunking Strategies Architecture

### Overview
Document preprocessing pipeline with multiple segmentation strategies for optimal retrieval granularity.

### Processing Pipeline

```mermaid
flowchart TD
    Input[Raw Documents] --> Cleaner[Text Cleaning]
    Cleaner --> Router{Document Type?}
    
    Router -->|PDF| PDFParser[PDF Parser]
    Router -->|HTML| HTMLParser[HTML Parser]
    Router -->|Text| TextParser[Text Parser]
    
    PDFParser --> ChunkRouter{Chunking Strategy?}
    HTMLParser --> ChunkRouter
    TextParser --> ChunkRouter
    
    ChunkRouter -->|Fixed| FixedChunk[Fixed-Size Chunking]
    ChunkRouter -->|Sentence| SentChunk[Sentence Chunking]
    ChunkRouter -->|Semantic| SemChunk[Semantic Chunking]
    
    FixedChunk --> QualityCheck[Chunk Quality Assessment]
    SentChunk --> QualityCheck
    SemChunk --> QualityCheck
    
    QualityCheck --> VectorStore[(Vector Store)]
    
    style Input fill:#e1f5fe
    style VectorStore fill:#fff3e0
```

### Chunking Strategy Comparison

| Strategy | Chunk Size | Boundary | Pros | Cons | Use Case |
|---|---|---|---|---|---|
| **Fixed** | 512 tokens | Token count | Fast, predictable | May split concepts | Large homogeneous docs |
| **Sentence** | Variable | Sentence boundaries | Preserves meaning units | Size variance | General purpose |
| **Semantic** | Variable | Topic changes | Coherent concepts | Complex, slower | Technical documents |

### Quality Metrics

```mermaid
graph LR
    subgraph Metrics["Chunk Quality Metrics"]
        A[Size Distribution] --> B[Coherence Score]
        B --> C[Boundary Quality]
        C --> D[Overlap Analysis]
    end
    
    subgraph Visualization["Quality Visualization"]
        E[Histogram: Token Counts]
        F[Heatmap: Coherence Scores]
        G[Graph: Boundary Precision]
    end
```

### Implementation Pattern

```python
class ChunkingPipeline:
    def __init__(self, strategy: str = "sentence"):
        self.strategy = strategy
        self.chunkers = {
            "fixed": FixedSizeChunker(chunk_size=512),
            "sentence": SentenceChunker(),
            "semantic": SemanticChunker()
        }
        
    def process_document(self, doc: Document) -> List[Chunk]:
        # Text cleaning and preprocessing
        cleaned_text = self.clean_text(doc.content)
        
        # Apply chunking strategy
        chunker = self.chunkers[self.strategy]
        chunks = chunker.chunk(cleaned_text)
        
        # Quality assessment
        quality_scores = self.assess_quality(chunks)
        
        return self.filter_chunks(chunks, quality_scores)
```

---

## 3. Hybrid Retrieval Architecture

### Overview
Multi-modal search combining dense semantic similarity and sparse keyword matching through Reciprocal Rank Fusion (RRF).

### Fusion Architecture

```mermaid
graph TD
    Query[User Query] --> Dense[Dense Retrieval]
    Query --> Sparse[Sparse Retrieval]
    
    Dense --> DenseEmbed[Query Embedding]
    DenseEmbed --> VectorDB[(Vector Database)]
    VectorDB --> DenseResults[Dense Top-K]
    
    Sparse --> TokenizeQ[Query Tokenization]
    TokenizeQ --> BM25[(BM25 Index)]
    BM25 --> SparseResults[Sparse Top-K]
    
    DenseResults --> RRF[Reciprocal Rank Fusion]
    SparseResults --> RRF
    
    RRF --> FusedResults[Fused Rankings]
    FusedResults --> Context[Context Assembly]
    
    style Query fill:#e1f5fe
    style RRF fill:#fff3e0
    style Context fill:#e8f5e8
```

### RRF Algorithm Details

The Reciprocal Rank Fusion combines rankings from multiple retrieval systems:

```
RRF_score(d) = Σ(1 / (k + rank_i(d)))
```

Where:
- `d` is a document
- `rank_i(d)` is the rank of document `d` in retrieval system `i`
- `k` is a smoothing constant (typically 60)

### Performance Characteristics

| Metric | Dense Only | Sparse Only | Hybrid (RRF) |
|---|---|---|---|
| **Semantic Queries** | 0.85 | 0.45 | 0.88 |
| **Exact Matches** | 0.20 | 0.95 | 0.92 |
| **Mixed Queries** | 0.65 | 0.70 | 0.89 |
| **Latency (ms)** | 15 | 8 | 23 |

### Implementation Pattern

```python
class HybridRetrieval:
    def __init__(self, dense_retriever, sparse_retriever, k: int = 60):
        self.dense = dense_retriever
        self.sparse = sparse_retriever
        self.rrf_k = k
        
    def retrieve(self, query: str, k: int = 10) -> List[Document]:
        # Get results from both retrievers
        dense_results = self.dense.retrieve(query, k * 2)
        sparse_results = self.sparse.retrieve(query, k * 2)
        
        # Apply RRF fusion
        fused_scores = self.reciprocal_rank_fusion(
            dense_results, sparse_results
        )
        
        # Return top-k fused results
        return sorted(fused_scores.items(), 
                     key=lambda x: x[1], reverse=True)[:k]
        
    def reciprocal_rank_fusion(self, dense_results, sparse_results):
        scores = {}
        
        # Score from dense retrieval
        for rank, (doc_id, _) in enumerate(dense_results):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (self.rrf_k + rank + 1)
            
        # Score from sparse retrieval
        for rank, (doc_id, _) in enumerate(sparse_results):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (self.rrf_k + rank + 1)
            
        return scores
```

---

## 4. Reranking Architecture

### Overview
Two-stage retrieval system: fast candidate retrieval followed by expensive but precise cross-encoder reranking.

### Two-Stage Pipeline

```mermaid
sequenceDiagram
    participant U as User
    participant R as Retriever
    participant C as Candidate Pool
    participant X as Cross-Encoder
    participant G as Generator
    
    U->>R: Query
    R->>C: Fast retrieval (BM25 + Dense)
    C->>R: Top-100 candidates
    R->>X: Query + candidates
    X->>X: Pairwise scoring
    X->>R: Reranked top-10
    R->>G: Precision-ranked results
    G->>U: Generated response
```

### Cross-Encoder vs Bi-Encoder Trade-offs

| Aspect | Bi-Encoder (Dense) | Cross-Encoder (Reranker) |
|---|---|---|
| **Architecture** | Separate query/doc encoders | Joint query-doc encoder |
| **Interaction** | Dot product similarity | Full attention interaction |
| **Speed** | Fast (pre-computed embeddings) | Slow (runtime computation) |
| **Accuracy** | Good semantic matching | Superior relevance scoring |
| **Scalability** | Excellent (millions of docs) | Limited (hundreds of candidates) |

### Performance Analysis

```mermaid
graph LR
    subgraph Accuracy["Accuracy Improvement"]
        A[Retrieval Only: P@3 = 0.65] --> B[+ Reranking: P@3 = 0.82]
    end
    
    subgraph Latency["Latency Trade-off"]
        C[Retrieval: 15ms] --> D[+ Reranking: 125ms]
    end
    
    subgraph Memory["Memory Usage"]
        E[Bi-encoder: 90MB]
        F[Cross-encoder: 67MB]
        G[Total: 157MB]
    end
```

### Implementation Pattern

```python
class RerankedRetrieval:
    def __init__(self, retriever, reranker_model: str):
        self.retriever = retriever
        self.reranker = CrossEncoder(reranker_model)
        
    def retrieve(self, query: str, k: int = 5, 
                 candidate_k: int = 50) -> List[Document]:
        # Stage 1: Fast candidate retrieval
        candidates = self.retriever.retrieve(query, candidate_k)
        
        # Stage 2: Cross-encoder reranking
        pairs = [(query, doc.content) for doc in candidates]
        scores = self.reranker.predict(pairs)
        
        # Combine scores with documents
        scored_docs = list(zip(candidates, scores))
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        
        return [doc for doc, score in scored_docs[:k]]
```

## Architecture Decision Records (ADRs)

### ADR-001: Vector Database Selection
**Decision**: Use FAISS for development, Qdrant for production
**Reasoning**: FAISS provides fast prototyping with exact search, Qdrant adds production features (filtering, API, persistence)
**Consequences**: Code compatibility maintained, production deployment simplified

### ADR-002: Embedding Model Choice
**Decision**: Standardize on all-MiniLM-L6-v2 for tutorials
**Reasoning**: Good balance of performance and size, widely adopted, stable
**Consequences**: Consistent baselines across notebooks, easy to upgrade

### ADR-003: Chunking Strategy Default
**Decision**: Sentence-based chunking as default
**Reasoning**: Preserves semantic units, handles variable document types
**Consequences**: Better retrieval quality than fixed-size, acceptable performance

## Next Steps

These foundation architectures enable:
1. **Query Intelligence** (Notebooks 5-7): Advanced query understanding and expansion
2. **Graph RAG** (Notebook 8): Multi-hop reasoning over structured knowledge
3. **Production Engineering** (Notebooks 13-15): Scaling and reliability patterns

Each advanced architecture builds upon these foundations while addressing specific use cases and scaling requirements.