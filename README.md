# RAG Engineering Tutorial Series

A hands-on, progressive tutorial series teaching RAG from first principles through **production engineering**. The curriculum includes **63 Jupyter notebooks** (00 harness + 01–62) organized in 13 stages, all using a shared fictional SaaS corpus — **Orion Analytics**.

- **Notebooks 01–26**: Core techniques (retrieval, chunking, evaluation, generation-time RAG, deployment)
- **Notebooks 27–62**: Production engineering, enterprise projects, and infrastructure

See the full map: **[notebooks/README.md](notebooks/README.md)** (all 62 notebooks with paths and API requirements).

No paid embedding APIs required for many notebooks (e.g. 01–04, 10–12, 15, 18–19, 24–25, 27–34). LLM-assisted notebooks use `gpt-4o-mini` or `claude-haiku-3-5` (< $0.50 for the original 26-notebook core path).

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

## Learning Path (Core 01–26)

The table below lists the original core series. Notebooks **27–62** extend into async pipelines, governance, enterprise verticals, and infrastructure — see [notebooks/README.md](notebooks/README.md).

| # | Notebook | Title | API Key? | Est. Time |
|---|----------|-------|----------|-----------|
| 01 | [01_naive_rag](notebooks/01_naive_rag.ipynb) | Naive RAG: Dense Retrieval Baseline | No | ~20 min |
| 02 | [02_chunking_strategies](notebooks/02_chunking_strategies.ipynb) | Chunking Strategies: Fixed, Sentence, and Semantic | No | ~25 min |
| 03 | [03_hybrid_retrieval](notebooks/03_hybrid_retrieval.ipynb) | Hybrid Retrieval: BM25 + Dense + RRF | No | ~25 min |
| 04 | [04_reranking](notebooks/04_reranking.ipynb) | Re-ranking: Cross-Encoder Precision | No | ~20 min |
| 05 | [05_query_rewriting](notebooks/05_query_rewriting.ipynb) | Query Rewriting: LLM-Assisted Disambiguation | Yes | ~20 min |
| 06 | [06_multi_query](notebooks/06_multi_query.ipynb) | Multi-Query Expansion: Maximise Retrieval Coverage | Yes | ~20 min |
| 07 | [07_hyde](notebooks/07_hyde.ipynb) | HyDE: Hypothetical Document Embeddings | Yes | ~20 min |
| 08 | [08_graph_rag](notebooks/08_graph_rag.ipynb) | Graph RAG: Knowledge Graph for Multi-Hop Queries | Yes | ~30 min |
| 09 | [09_agentic_retrieval](notebooks/09_agentic_retrieval.ipynb) | Agentic Retrieval: Intent-Driven Tool Selection | Yes | ~30 min |
| 10 | [10_colbert](notebooks/10_colbert.ipynb) | ColBERT: Late Interaction Retrieval | No | ~25 min |
| 11 | [11_embedding_benchmarking](notebooks/11_embedding_benchmarking.ipynb) | Embedding Benchmarking: Choosing the Right Model | No | ~20 min |
| 12 | [12_quantized_indexes](notebooks/12_quantized_indexes.ipynb) | Quantized Indexes: Memory-Efficient Vector Search | No | ~25 min |
| 13 | [13_contextual_retrieval](notebooks/13_contextual_retrieval.ipynb) | Contextual Retrieval: LLM-Augmented Chunk Context | Yes | ~25 min |
| 14 | [14_proposition_chunking](notebooks/14_proposition_chunking.ipynb) | Proposition Chunking: Atomic Fact Extraction | Yes | ~25 min |
| 15 | [15_parent_child_chunking](notebooks/15_parent_child_chunking.ipynb) | Parent-Child Chunking: Retrieve Small, Return Large | No | ~20 min |
| 16 | [16_ragas](notebooks/16_ragas.ipynb) | RAGAS: Automated RAG Evaluation Framework | Yes | ~25 min |
| 17 | [17_deepeval](notebooks/17_deepeval.ipynb) | DeepEval: LLM-as-Judge Evaluation Suite | Yes | ~25 min |
| 18 | [18_splade](notebooks/18_splade.ipynb) | SPLADE: Learned Sparse Retrieval | No | ~25 min |
| 19 | [19_mmr](notebooks/19_mmr.ipynb) | MMR: Maximum Marginal Relevance for Diversity | No | ~15 min |
| 20 | [20_flare](notebooks/20_flare.ipynb) | FLARE: Forward-Looking Active Retrieval | Yes | ~25 min |
| 21 | [21_self_rag](notebooks/21_self_rag.ipynb) | Self-RAG: Reflection Tokens for Adaptive Retrieval | Yes | ~25 min |
| 22 | [22_llmlingua](notebooks/22_llmlingua.ipynb) | LLMLingua: Prompt Compression for Efficient Generation | Yes | ~20 min |
| 23 | [23_context_ordering](notebooks/23_context_ordering.ipynb) | Context Ordering: Lost-in-the-Middle Mitigation | Yes | ~20 min |
| 24 | [24_qdrant](notebooks/24_qdrant.ipynb) | Qdrant: Production-Grade Filtered Vector Retrieval | No | ~25 min |
| 25 | [25_semantic_caching](notebooks/25_semantic_caching.ipynb) | Semantic Caching: Skip Redundant Retrieval and Generation | No | ~20 min |
| 26 | [26_tracing](notebooks/26_tracing.ipynb) | Tracing: Stage-Level Latency and Token Instrumentation | Yes | ~20 min |

### Extended track (27–62)

| Range | Topics |
|-------|--------|
| 27–34 | Async pipelines, streaming, batching, failover, ACL, audit, cost, governance |
| 35–42 | Multimodal, temporal, multilingual, code RAG, memory, federated search |
| 43–46 | Enterprise: legal, medical, financial, technical documentation |
| 47–50 | Apps: support, code assistant, research, incident response |
| 51–62 | Infrastructure: scaling, caching, monitoring, security, privacy |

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
