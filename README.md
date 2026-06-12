# RAG Engineering Tutorial Series

A hands-on, progressive tutorial series teaching RAG from first principles through **production engineering**. The curriculum includes **63 Jupyter notebooks** (00 harness + 01–62) organized in 13 stages, plus a **7-notebook Context Engineering track** (A–G), all using a shared fictional SaaS corpus — **Orion Analytics**.

- **Stage 1–8 (NB 01–26)**: Core techniques — retrieval, chunking, evaluation, generation-time RAG, deployment
- **Stage 9–13 (NB 27–62)**: Production engineering, enterprise verticals, and infrastructure
- **Context Engineering (A–G)**: Context window management, prompt engineering, multi-turn memory, and observability

No paid embedding APIs required for the majority of notebooks. LLM-assisted notebooks (marked **Yes**) use `gpt-4o-mini` or `claude-haiku-3-5` — the full series costs < $0.50 in API calls.

---

## Setup

Requires [uv](https://docs.astral.sh/uv/) (Python 3.11+).

```bash
# 1. Install dependencies (creates .venv automatically)
uv sync

# Optional: regenerate extended notebooks 27–62 after curriculum edits
uv run python tools/rebuild_curriculum.py

# 2. Download NLTK data (needed for NB02)
uv run python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"

# 3. Copy the API key template (required for NB05–09)
cp .env.example .env
# Then edit .env and set OPENAI_API_KEY or ANTHROPIC_API_KEY

# 4. Launch Jupyter
uv run jupyter notebook notebooks/
```

### Validate the shared module

Run from the `rag-engineering/` directory:

```bash
uv run python -c "
from shared.corpus import DOCUMENTS
from shared.metrics import precision_at_k, mean_reciprocal_rank
assert len(DOCUMENTS) == 36
print('Shared module OK —', len(DOCUMENTS), 'documents loaded')
"
```

---

## Complete Learning Path (00–62)

| # | Notebook | Title | API Key? | Est. Time |
|---|----------|-------|----------|-----------|
| 00 | [00_evaluation_harness](notebooks/00_evaluation_harness.ipynb) | Evaluation Harness: Cross-Notebook Retrieval Baseline | No | ~20 min |
| **Stage 1 — Foundations** |||||
| 01 | [01_naive_rag](notebooks/01_naive_rag.ipynb) | Naive RAG: Dense Retrieval Baseline | No | ~20 min |
| 02 | [02_chunking_strategies](notebooks/02_chunking_strategies.ipynb) | Chunking Strategies: Fixed, Sentence, and Semantic | No | ~25 min |
| 03 | [03_hybrid_retrieval](notebooks/03_hybrid_retrieval.ipynb) | Hybrid Retrieval: BM25 + Dense + RRF | No | ~25 min |
| 04 | [04_reranking](notebooks/04_reranking.ipynb) | Re-ranking: Cross-Encoder Precision | No | ~20 min |
| **Stage 2 — Query Intelligence** |||||
| 05 | [05_query_rewriting](notebooks/05_query_rewriting.ipynb) | Query Rewriting: LLM-Assisted Disambiguation | Yes | ~20 min |
| 06 | [06_multi_query](notebooks/06_multi_query.ipynb) | Multi-Query Expansion: Maximise Retrieval Coverage | Yes | ~20 min |
| 07 | [07_hyde](notebooks/07_hyde.ipynb) | HyDE: Hypothetical Document Embeddings | Yes | ~20 min |
| **Stage 3 — Core Retrieval** |||||
| 08 | [08_graph_rag](notebooks/08_graph_rag.ipynb) | Graph RAG: Knowledge Graph for Multi-Hop Queries | Yes | ~30 min |
| 09 | [09_agentic_retrieval](notebooks/09_agentic_retrieval.ipynb) | Agentic Retrieval: Intent-Driven Tool Selection | Yes | ~30 min |
| **Stage 4 — Models & Index** |||||
| 10 | [10_colbert](notebooks/10_colbert.ipynb) | ColBERT: Late Interaction Retrieval | No | ~25 min |
| 11 | [11_embedding_benchmarking](notebooks/11_embedding_benchmarking.ipynb) | Embedding Benchmarking: Choosing the Right Model | No | ~20 min |
| 12 | [12_quantized_indexes](notebooks/12_quantized_indexes.ipynb) | Quantized Indexes: Memory-Efficient Vector Search | No | ~25 min |
| **Stage 5 — Advanced Chunking** |||||
| 13 | [13_contextual_retrieval](notebooks/13_contextual_retrieval.ipynb) | Contextual Retrieval: LLM-Augmented Chunk Context | Yes | ~25 min |
| 14 | [14_proposition_chunking](notebooks/14_proposition_chunking.ipynb) | Proposition Chunking: Atomic Fact Extraction | Yes | ~25 min |
| 15 | [15_parent_child_chunking](notebooks/15_parent_child_chunking.ipynb) | Parent-Child Chunking: Retrieve Small, Return Large | No | ~20 min |
| **Stage 6 — Evaluation** |||||
| 16 | [16_ragas](notebooks/16_ragas.ipynb) | RAGAS: Automated RAG Evaluation Framework | Yes | ~25 min |
| 17 | [17_deepeval](notebooks/17_deepeval.ipynb) | DeepEval: LLM-as-Judge Evaluation Suite | Yes | ~25 min |
| 18 | [18_splade](notebooks/18_splade.ipynb) | SPLADE: Learned Sparse Retrieval | No | ~25 min |
| 19 | [19_mmr](notebooks/19_mmr.ipynb) | MMR: Maximum Marginal Relevance for Diversity | No | ~15 min |
| **Stage 7 — Generation-Time RAG** |||||
| 20 | [20_flare](notebooks/20_flare.ipynb) | FLARE: Forward-Looking Active Retrieval | Yes | ~25 min |
| 21 | [21_self_rag](notebooks/21_self_rag.ipynb) | Self-RAG: Reflection Tokens for Adaptive Retrieval | Yes | ~25 min |
| 22 | [22_llmlingua](notebooks/22_llmlingua.ipynb) | LLMLingua: Prompt Compression for Efficient Generation | Yes | ~20 min |
| 23 | [23_context_ordering](notebooks/23_context_ordering.ipynb) | Context Ordering: Lost-in-the-Middle Mitigation | Yes | ~20 min |
| **Stage 8 — Deployment** |||||
| 24 | [24_qdrant](notebooks/24_qdrant.ipynb) | Qdrant: Production-Grade Filtered Vector Retrieval | No | ~25 min |
| 25 | [25_semantic_caching](notebooks/25_semantic_caching.ipynb) | Semantic Caching: Skip Redundant Retrieval and Generation | No | ~20 min |
| 26 | [26_tracing](notebooks/26_tracing.ipynb) | Tracing: Stage-Level Latency and Token Instrumentation | Yes | ~20 min |
| **Stage 9 — Production Engineering** |||||
| 27 | [27_async_pipelines](notebooks/27_async_pipelines.ipynb) | Async Pipelines: Concurrent Retrieval | No | ~25 min |
| 28 | [28_streaming_responses](notebooks/28_streaming_responses.ipynb) | Streaming Responses: Token-by-Token Delivery | No | ~25 min |
| 29 | [29_batch_processing](notebooks/29_batch_processing.ipynb) | Batch Processing: High-Throughput Indexing | No | ~25 min |
| 30 | [30_failover_systems](notebooks/30_failover_systems.ipynb) | Failover Systems: Redundancy and Recovery | No | ~25 min |
| 31 | [31_access_control](notebooks/31_access_control.ipynb) | Access Control: Multi-Tenant Retrieval | No | ~25 min |
| 32 | [32_audit_logging](notebooks/32_audit_logging.ipynb) | Audit Logging: Compliance and Governance | No | ~25 min |
| 33 | [33_cost_monitoring](notebooks/33_cost_monitoring.ipynb) | Cost Monitoring: Usage Tracking | No | ~20 min |
| 34 | [34_data_governance](notebooks/34_data_governance.ipynb) | Data Governance: Lineage and Privacy | No | ~25 min |
| **Stage 10 — Advanced Topics** |||||
| 35 | [35_multimodal_rag](notebooks/35_multimodal_rag.ipynb) | Multimodal RAG: Text and Image Retrieval | No | ~25 min |
| 36 | [36_temporal_rag](notebooks/36_temporal_rag.ipynb) | Temporal RAG: Time-Aware Retrieval | No | ~25 min |
| 37 | [37_cross_language](notebooks/37_cross_language.ipynb) | Cross-Language RAG: Multilingual Retrieval | No | ~25 min |
| 38 | [38_code_rag](notebooks/38_code_rag.ipynb) | Code RAG: Repository Understanding | No | ~25 min |
| 39 | [39_memory_systems](notebooks/39_memory_systems.ipynb) | Memory Systems: Long-Term Conversation Memory | No | ~25 min |
| 40 | [40_meta_learning](notebooks/40_meta_learning.ipynb) | Meta-Learning: Adaptive Retrieval | No | ~25 min |
| 41 | [41_federated_search](notebooks/41_federated_search.ipynb) | Federated Search: Distributed Knowledge | No | ~25 min |
| 42 | [42_causal_reasoning](notebooks/42_causal_reasoning.ipynb) | Causal Reasoning: Chain-of-Thought Retrieval | No | ~25 min |
| **Stage 11 — Enterprise Projects** |||||
| 43 | [43_legal_rag](notebooks/43_legal_rag.ipynb) | Legal RAG: Contract Analysis & Compliance Checking | Yes | ~30 min |
| 44 | [44_medical_rag](notebooks/44_medical_rag.ipynb) | Medical RAG: Literature Review | No | ~25 min |
| 45 | [45_financial_rag](notebooks/45_financial_rag.ipynb) | Financial RAG: Regulatory Filings | No | ~25 min |
| 46 | [46_technical_docs](notebooks/46_technical_docs.ipynb) | Technical Docs RAG: API Troubleshooting | No | ~25 min |
| **Stage 12 — Production Apps** |||||
| 47 | [47_customer_support](notebooks/47_customer_support.ipynb) | Customer Support RAG: Ticket Routing | No | ~25 min |
| 48 | [48_code_assistant](notebooks/48_code_assistant.ipynb) | Code Assistant: Repository Q&A | No | ~25 min |
| 49 | [49_research_assistant](notebooks/49_research_assistant.ipynb) | Research Assistant: Paper Synthesis | No | ~25 min |
| 50 | [50_incident_response](notebooks/50_incident_response.ipynb) | Incident Investigation: Ops Debugging | No | ~25 min |
| **Stage 13 — Infrastructure** |||||
| 51 | [51_horizontal_scaling](notebooks/51_horizontal_scaling.ipynb) | Horizontal Scaling: Load and Replicas | No | ~25 min |
| 52 | [52_caching_strategies](notebooks/52_caching_strategies.ipynb) | Caching Strategies: Multi-Level Cache | No | ~25 min |
| 53 | [53_load_balancing](notebooks/53_load_balancing.ipynb) | Load Balancing: Traffic Distribution | No | ~25 min |
| 54 | [54_resource_optimization](notebooks/54_resource_optimization.ipynb) | Resource Optimization: GPU/CPU Tuning | No | ~25 min |
| 55 | [55_monitoring_dashboards](notebooks/55_monitoring_dashboards.ipynb) | Monitoring Dashboards: Metrics and SLOs | No | ~25 min |
| 56 | [56_alert_management](notebooks/56_alert_management.ipynb) | Alert Management: SLO-Based Alerts | No | ~20 min |
| 57 | [57_capacity_planning](notebooks/57_capacity_planning.ipynb) | Capacity Planning: Growth Forecasting | No | ~25 min |
| 58 | [58_incident_response_ops](notebooks/58_incident_response_ops.ipynb) | Incident Response Ops: Production Debugging | No | ~25 min |
| 59 | [59_data_security](notebooks/59_data_security.ipynb) | Data Security: Encryption and Secrets | No | ~25 min |
| 60 | [60_prompt_injection](notebooks/60_prompt_injection.ipynb) | Prompt Injection: Retrieval Attack Surface | No | ~25 min |
| 61 | [61_audit_compliance](notebooks/61_audit_compliance.ipynb) | Audit Compliance: SOC2 and GDPR | No | ~25 min |
| 62 | [62_privacy_protection](notebooks/62_privacy_protection.ipynb) | Privacy Protection: Anonymization | No | ~25 min |
| **Context Engineering Track** |||||
| 63 | [A_window_fundamentals](notebooks/context/A_window_fundamentals.ipynb) | Context Management A — Window Fundamentals, Construction & Token Budgeting | No | ~25 min |
| 64 | [B_compression_filtering](notebooks/context/B_compression_filtering.ipynb) | Context Management B — Compression, Pruning & Relevance Filtering | No | ~25 min |
| 65 | [C_multiturn_memory](notebooks/context/C_multiturn_memory.ipynb) | Context Management C — Multi-Turn Conversation Memory & Staleness | No | ~25 min |
| 66 | [D_debugging_evaluation](notebooks/context/D_debugging_evaluation.ipynb) | Context Management D — Debugging, Inspection & Quality Evaluation | No | ~25 min |
| 67 | [E_security_observability](notebooks/context/E_security_observability.ipynb) | Context Management E — Security, Observability & Agentic Context | No | ~25 min |
| 68 | [F_prompt_management](notebooks/context/F_prompt_management.ipynb) | Context Management F — Prompt Management: Templates, Registries & Token Budgets | No | ~25 min |
| 69 | [G_prompt_versioning](notebooks/context/G_prompt_versioning.ipynb) | Context Management G — Prompt Versioning, A/B Testing & Rollback | No | ~25 min |

---

## Open-Source Path (No API Key)

Notebooks **01–04, 10–12, 15, 18–19, 24–25** run entirely on free, open-source models:

- `all-MiniLM-L6-v2` (sentence-transformers) for dense embeddings — downloads ~90 MB on first run
- `cross-encoder/ms-marco-MiniLM-L-6-v2` for re-ranking — downloads ~68 MB on first run
- `BM25Okapi` (rank-bm25) for keyword search
- FAISS CPU for vector indexing

All models are downloaded automatically by the notebooks on first run.

---

## LLM-Assisted Path (API Key Required)

Notebooks **05–09, 13–14, 16–17, 20–23, 26** call an LLM for query rewriting, multi-query expansion, HyDE, triple extraction, agentic intent classification, contextual chunk augmentation, proposition extraction, RAGAS/DeepEval evaluation, FLARE active retrieval, Self-RAG reflection, prompt compression, context-ordered generation, and pipeline tracing.

Set at least one key in `.env`:

```
OPENAI_API_KEY=sk-...        # uses gpt-4o-mini
ANTHROPIC_API_KEY=sk-ant-... # uses claude-haiku-3-5 (alternative)
```

The notebooks auto-detect which key is set and use the corresponding provider. Both models are inexpensive — the full series costs < $0.10.

---

## The Orion Analytics Corpus

The shared corpus (`shared/corpus.py`) contains **36 documents** about a fictional SaaS BI platform:

| Source | Count | Examples |
|--------|-------|---------|
| `product-docs` | 9 | Anomaly Detection how-it-works, CSV connector setup, API reference |
| `support` | 9 | Error code OA-4051, dashboard export failures, alert troubleshooting |
| `blog` | 9 | Engineering deep-dives on anomaly detection, HyDE, graph analytics |
| `changelog` | 9 | v2.0–v2.9 release notes with named feature changes |

This variety is intentional — it creates the exact failure modes each technique fixes:
- Support articles with error codes → expose dense retrieval's weakness (NB01, NB03)
- Long product docs with context at chunk boundaries → expose fixed chunking (NB02)
- Changelog entries spanning multiple versions → require graph traversal (NB08)

---

## Further Reading

- **Retrieval-Augmented Generation**: Lewis et al. (2020) — [arxiv.org/abs/2005.11401](https://arxiv.org/abs/2005.11401)
- **HyDE (Hypothetical Document Embeddings)**: Gao et al. (2022) — [arxiv.org/abs/2212.10496](https://arxiv.org/abs/2212.10496)
- **BM25 and Information Retrieval**: Robertson & Zaragoza (2009) — [nowpublishers.com/article/Details/INR-019](https://www.nowpublishers.com/article/Details/INR-019)
- **Graph RAG**: Edge et al. (2024) — [arxiv.org/abs/2404.16130](https://arxiv.org/abs/2404.16130)
- **Reciprocal Rank Fusion**: Cormack et al. (2009) — [dl.acm.org/doi/10.1145/1571941.1572114](https://dl.acm.org/doi/10.1145/1571941.1572114)
- **ColBERT Late Interaction**: Khattab & Zaharia (2020) — [arxiv.org/abs/2004.12832](https://arxiv.org/abs/2004.12832)
- **SPLADE Sparse Retrieval**: Formal et al. (2021) — [arxiv.org/abs/2109.10086](https://arxiv.org/abs/2109.10086)
- **Contextual Retrieval**: Anthropic (2024) — [anthropic.com/news/contextual-retrieval](https://www.anthropic.com/news/contextual-retrieval)
- **RAGAS**: Es et al. (2023) — [arxiv.org/abs/2309.15217](https://arxiv.org/abs/2309.15217)
- **FLARE**: Jiang et al. (2023) — [arxiv.org/abs/2305.06983](https://arxiv.org/abs/2305.06983)
- **Self-RAG**: Asai et al. (2023) — [arxiv.org/abs/2310.11511](https://arxiv.org/abs/2310.11511)
- **LLMLingua Prompt Compression**: Jiang et al. (2023) — [arxiv.org/abs/2310.05736](https://arxiv.org/abs/2310.05736)
- **Lost in the Middle**: Liu et al. (2023) — [arxiv.org/abs/2307.03172](https://arxiv.org/abs/2307.03172)
- **Maximum Marginal Relevance**: Carbonell & Goldstein (1998) — [dl.acm.org/doi/10.1145/290941.291025](https://dl.acm.org/doi/10.1145/290941.291025)
