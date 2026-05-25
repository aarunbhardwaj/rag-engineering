# RAG Engineering — 62-Notebook Curriculum

Complete learning path from naive retrieval to production RAG systems. All notebooks use the **Orion Analytics** corpus (`shared/corpus.py`, 36 documents).

## Quick links

| Stage | Notebooks | Focus |
|-------|-----------|--------|
| [Evaluation harness](#evaluation-harness-00) | 00 | Cross-notebook P@k baseline |
| [Foundations](#stage-1-foundations-01-04) | 01–04 | Dense, chunking, hybrid, rerank |
| [Query intelligence](#stage-2-query-intelligence-05-07) | 05–07 | Rewrite, multi-query, HyDE |
| [Core retrieval arc](#stage-3-core-retrieval-08-09) | 08–09 | Graph, agentic |
| [Models & index](#stage-4-models--index-10-12) | 10–12 | ColBERT, embeddings, quantization |
| [Advanced chunking](#stage-5-advanced-chunking-13-15) | 13–15 | Contextual, proposition, parent-child |
| [Evaluation](#stage-6-evaluation-16-19) | 16–19 | RAGAS, DeepEval, SPLADE, MMR |
| [Generation-time RAG](#stage-7-generation-time-rag-20-23) | 20–23 | FLARE, Self-RAG, compression, ordering |
| [Deployment](#stage-8-deployment-24-26) | 24–26 | Qdrant, cache, tracing |
| [Production engineering](#stage-9-production-engineering-27-34) | 27–34 | Async, streaming, governance |
| [Advanced topics](#stage-10-advanced-topics-35-42) | 35–42 | Multimodal, temporal, federated, etc. |
| [Enterprise projects](#stage-11-enterprise-projects-43-46) | 43–46 | Legal, medical, financial, tech docs |
| [Production apps](#stage-12-production-apps-47-50) | 47–50 | Support, code, research, incidents |
| [Infrastructure](#stage-13-infrastructure-51-62) | 51–62 | Scaling, security, compliance |

## Evaluation harness (00)

| 00 | [00_evaluation_harness.ipynb](00_evaluation_harness.ipynb) | No |

Run after changing indexes or fusion — writes `datasets/evaluation-sets/harness_latest.json`.

## Stage 1: Foundations (01–04)

| NB | File | API? |
|----|------|------|
| 01 | [01_naive_rag.ipynb](01_naive_rag.ipynb) | No |
| 02 | [02_chunking_strategies.ipynb](02_chunking_strategies.ipynb) | No |
| 03 | [03_hybrid_retrieval.ipynb](03_hybrid_retrieval.ipynb) | No |
| 04 | [04_reranking.ipynb](04_reranking.ipynb) | No |

## Stage 2: Query intelligence (05–07)

| 05 | [05_query_rewriting.ipynb](05_query_rewriting.ipynb) | Yes |
| 06 | [06_multi_query.ipynb](06_multi_query.ipynb) | Yes |
| 07 | [07_hyde.ipynb](07_hyde.ipynb) | Yes |

## Stage 3: Core retrieval (08–09)

| 08 | [08_graph_rag.ipynb](08_graph_rag.ipynb) | Yes |
| 09 | [09_agentic_retrieval.ipynb](09_agentic_retrieval.ipynb) | Yes |

## Stage 4: Models & index (10–12)

| 10 | [10_colbert.ipynb](10_colbert.ipynb) | No |
| 11 | [11_embedding_benchmarking.ipynb](11_embedding_benchmarking.ipynb) | No |
| 12 | [12_quantized_indexes.ipynb](12_quantized_indexes.ipynb) | No |

## Stage 5: Advanced chunking (13–15)

| 13 | [13_contextual_retrieval.ipynb](13_contextual_retrieval.ipynb) | Yes |
| 14 | [14_proposition_chunking.ipynb](14_proposition_chunking.ipynb) | Yes |
| 15 | [15_parent_child_chunking.ipynb](15_parent_child_chunking.ipynb) | No |

## Stage 6: Evaluation (16–19)

| 16 | [16_ragas.ipynb](16_ragas.ipynb) | Yes |
| 17 | [17_deepeval.ipynb](17_deepeval.ipynb) | Yes |
| 18 | [18_splade.ipynb](18_splade.ipynb) | No |
| 19 | [19_mmr.ipynb](19_mmr.ipynb) | No |

## Stage 7: Generation-time RAG (20–23)

| 20 | [20_flare.ipynb](20_flare.ipynb) | Yes |
| 21 | [21_self_rag.ipynb](21_self_rag.ipynb) | Yes |
| 22 | [22_llmlingua.ipynb](22_llmlingua.ipynb) | Yes |
| 23 | [23_context_ordering.ipynb](23_context_ordering.ipynb) | Yes |

## Stage 8: Deployment (24–26)

| 24 | [24_qdrant.ipynb](24_qdrant.ipynb) | No |
| 25 | [25_semantic_caching.ipynb](25_semantic_caching.ipynb) | No |
| 26 | [26_tracing.ipynb](26_tracing.ipynb) | Yes |

## Stage 9: Production engineering (27–34)

| 27 | [27_async_pipelines.ipynb](27_async_pipelines.ipynb) | No |
| 28 | [28_streaming_responses.ipynb](28_streaming_responses.ipynb) | No |
| 29 | [29_batch_processing.ipynb](29_batch_processing.ipynb) | No |
| 30 | [30_failover_systems.ipynb](30_failover_systems.ipynb) | No |
| 31 | [31_access_control.ipynb](31_access_control.ipynb) | No |
| 32 | [32_audit_logging.ipynb](32_audit_logging.ipynb) | No |
| 33 | [33_cost_monitoring.ipynb](33_cost_monitoring.ipynb) | No |
| 34 | [34_data_governance.ipynb](34_data_governance.ipynb) | No |

## Stage 10: Advanced topics (35–42)

| 35–42 | [35_multimodal_rag.ipynb](35_multimodal_rag.ipynb) … [42_causal_reasoning.ipynb](42_causal_reasoning.ipynb) | No |

## Stage 11: Enterprise projects (43–46)

| 43 | [43_legal_rag.ipynb](43_legal_rag.ipynb) | Yes |
| 44 | [44_medical_rag.ipynb](44_medical_rag.ipynb) | No |
| 45 | [45_financial_rag.ipynb](45_financial_rag.ipynb) | No |
| 46 | [46_technical_docs.ipynb](46_technical_docs.ipynb) | No |

## Stage 12: Production apps (47–50)

| 47–50 | [47_customer_support.ipynb](47_customer_support.ipynb) … [50_incident_response.ipynb](50_incident_response.ipynb) | No |

## Stage 13: Infrastructure (51–62)

| 51–62 | [51_horizontal_scaling.ipynb](51_horizontal_scaling.ipynb) … [62_privacy_protection.ipynb](62_privacy_protection.ipynb) | No |

## Shared modules

- `shared/corpus.py` — Orion documents
- `shared/metrics.py` — P@k, MRR
- `shared/eval.py` — centralized eval queries
- `shared/retrieval.py` — hybrid FAISS + BM25 + RRF
- `shared/evaluation/` — extended metrics and benchmarks

## Regenerate notebooks 27–62

```bash
uv run python tools/rebuild_curriculum.py
```

Each notebook follows the core structure: **concept markdown → build → demo → eval → failure → takeaway** (same pedagogy as 01–26).
