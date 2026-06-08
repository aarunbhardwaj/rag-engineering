"""Notebook specs 27–34: production engineering."""

from .builder import SETUP_BASE, SETUP_HYBRID, NotebookSpec


def specs_27_34() -> list[NotebookSpec]:
    return [
        NotebookSpec(
            27, "27_async_pipelines.ipynb", "Async Pipelines", "Concurrent Retrieval",
            "Overlap I/O-bound RAG stages with asyncio and measure throughput vs sequential execution.",
            "Unbounded concurrency triggers API rate limits (HTTP 429) and memory spikes.",
            """## Why Async Matters for Production RAG

A single RAG request spends most of its time **waiting** on embeddings, vector DB, and LLM I/O. `asyncio` runs many waits concurrently without one thread per request.

| Pattern | Best for | Risk |
|---------|----------|------|
| Sequential | Debugging | Slow under load |
| `asyncio.gather` | Batch queries | Needs semaphores |
| `run_in_executor` | Sync libraries like FAISS | GIL limits CPU |

Wrap `HybridRetriever` in `run_in_executor`, cap concurrency with `asyncio.Semaphore`, and compare wall-clock time for the same Orion queries.""",
            """import asyncio
from shared.retrieval import HybridRetriever
retriever = HybridRetriever(DOCUMENTS)
sem = asyncio.Semaphore(5)

async def retrieve_async(query: str, k: int = 5):
    async with sem:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: retriever.hybrid_search(query, k=k))

async def run_batch(queries):
    return await asyncio.gather(*[retrieve_async(q) for q in queries])
""",
            """queries = list(EVAL_QUERIES.keys())
t0 = time.perf_counter()
for q in queries:
    retriever.hybrid_search(q, k=5)
seq_ms = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
results = asyncio.run(run_batch(queries))
par_ms = (time.perf_counter() - t0) * 1000
print(f"Sequential: {seq_ms:.1f} ms | Concurrent: {par_ms:.1f} ms | Speedup: {seq_ms/max(par_ms,1):.2f}x")
for q, res in zip(queries, results):
    print(f"  {q[:38]:38s} -> {len(res)} docs")""",
            """print("Without Semaphore: 100 parallel LLM calls -> HTTP 429")
print("Production: cap concurrency (5–20) + exponential backoff")""",
            "28_streaming_responses.ipynb", 25,
        ),
        NotebookSpec(
            28, "28_streaming_responses.ipynb", "Streaming Responses", "Token-by-Token Delivery",
            "Stream output after retrieval to improve time-to-first-token (TTFB).",
            "Streaming before retrieval completes sends ungrounded text to users.",
            """## Streaming and Time-to-First-Token (TTFB)

Users judge latency by **TTFB**. Safe RAG pattern: **retrieve first, then stream** the answer. Optional: stream status lines ("Searching…") while retrieval runs.

We simulate chunked streaming (no API key) and measure retrieve time vs stream start.""",
            """def simulate_retrieval(query, k=3):
    r = HybridRetriever(DOCUMENTS)
    t0 = time.perf_counter()
    docs = r.hybrid_search(query, k=k)
    return docs, (time.perf_counter() - t0) * 1000

def stream_chunks(text, size=12):
    for i in range(0, len(text), size):
        yield text[i:i+size]
""",
            """q = list(EVAL_QUERIES.keys())[0]
docs, r_ms = simulate_retrieval(q)
answer = "Based on " + ", ".join(d["title"][:25] for d in docs)
t0 = time.perf_counter()
chunks = list(stream_chunks(answer))
ttfb = (time.perf_counter() - t0) * 1000
print(f"Retrieve {r_ms:.1f} ms | stream {ttfb:.1f} ms | preview: {''.join(chunks)[:80]}...")""",
            """print("FAILURE: stream answer before docs arrive -> hallucination risk")
print("Mitigation: gate tokens on retrieval_done event")""",
            "29_batch_processing.ipynb", 25,
        ),
        NotebookSpec(
            29, "29_batch_processing.ipynb", "Batch Processing", "High-Throughput Indexing",
            "Batch embeddings for index builds and measure throughput vs batch size.",
            "Tiny batches underutilize GPU/CPU during million-doc reindexes.",
            """## Batching Index Builds

`SentenceTransformer.encode` accepts `batch_size`. Larger batches improve throughput until memory limits. Production reindexes should be **idempotent** (stable IDs) and **checkpointed**.

We time embedding all 36 Orion docs at batch sizes 1, 4, 8, 16, 32.""",
            """from sentence_transformers import SentenceTransformer
model = SentenceTransformer("all-MiniLM-L6-v2")
texts = [d["content"] for d in DOCUMENTS]
""",
            """for bs in [1, 4, 8, 16, 32]:
    t0 = time.perf_counter()
    model.encode(texts, batch_size=bs, show_progress_bar=False)
    ms = (time.perf_counter() - t0) * 1000
    print(f"batch={bs:2d}  total={ms:6.1f}ms  per_doc={ms/len(texts):5.1f}ms")""",
            """print("FAILURE: batch=512 OOM on GPU — full reindex restarts")
print("Mitigation: checkpoint + dynamic batch size")""",
            "30_failover_systems.ipynb", 30,
            setup=SETUP_BASE,
            eval_code='print("See demo: fallback P@3 for error-code query.")',
        ),
        NotebookSpec(
            30, "30_failover_systems.ipynb", "Failover Systems", "Redundancy and Recovery",
            "Use primary hybrid retrieval and BM25 fallback when primary fails.",
            "Silent empty results look like 'no docs' instead of an outage.",
            """## Failover Patterns

1. **Primary**: hybrid retrieval  
2. **Fallback**: BM25-only when embed service is down  
3. **Circuit breaker**: skip primary after N failures  

We simulate primary failure on an error-code query and measure P@3.""",
            """from rank_bm25 import BM25Okapi
import numpy as np

class RetrieverWithFailover:
    def __init__(self, docs, healthy=True):
        self.docs, self.healthy = docs, healthy
        self.primary = HybridRetriever(docs)
        self.bm25 = BM25Okapi([d["content"].lower().split() for d in docs])
    def search(self, q, k=5):
        if self.healthy:
            return self.primary.hybrid_search(q, k=k)
        sc = self.bm25.get_scores(q.lower().split())
        top = np.argsort(sc)[::-1][:k]
        return [{**self.docs[i], "id": self.docs[i]["id"], "score": float(sc[i])} for i in top]
""",
            """q = "error code OA-4051"
rel = ["support-07"]
for ok in [True, False]:
    r = RetrieverWithFailover(DOCUMENTS, ok)
    ids = [x["id"] for x in r.search(q, 3)]
    print(f"{'primary' if ok else 'fallback':8s} P@3={precision_at_k(ids, rel, 3):.2f} {ids}")""",
            """empty_p3 = precision_at_k([], rel, 3)
print(f"Silent outage P@3={empty_p3:.2f} — alert on zero-hit spikes")""",
            "31_access_control.ipynb", 30,
            setup=SETUP_BASE,
            eval_code="""q='dashboard export not working'
ids=[d['id'] for d in search_with_acl(q,'tenant-support',3)]
print('ACL P@3=', precision_at_k(ids, get_relevant(q), 3), ids)""",
        ),
        NotebookSpec(
            31, "31_access_control.ipynb", "Access Control", "Multi-Tenant Retrieval",
            "Filter retrieval by tenant metadata to prevent cross-customer leaks.",
            "Missing ACL filters expose other tenants' support content.",
            """## Multi-Tenant ACL Filters

Every chunk needs `tenant_id`. At query time apply metadata filters before fusion. We map Orion `source` to synthetic tenants and verify support queries never return product-only silos incorrectly.""",
            """TENANT_MAP = {"docs":"tenant-product","blog":"tenant-product","support":"tenant-support","changelog":"tenant-product"}
def search_with_acl(query, tenant, k=5):
    r = HybridRetriever(DOCUMENTS)
    res = [d for d in r.hybrid_search(query, k=20) if TENANT_MAP.get(d.get("source"))==tenant]
    return res[:k]
""",
            """for tenant in ["tenant-support","tenant-product"]:
    res = search_with_acl("dashboard export", tenant, 3)
    print(tenant, [d["id"] for d in res])""",
            """print("FAILURE: filter only at generation, not retrieval -> leak in context")""",
            "32_audit_logging.ipynb", 30,
            setup=SETUP_BASE,
            eval_code="import os; print('audit lines', sum(1 for _ in open(AUDIT_PATH)) if os.path.exists(AUDIT_PATH) else 0)",
        ),
        NotebookSpec(
            32, "32_audit_logging.ipynb", "Audit Logging", "Compliance and Governance",
            "Log structured retrieval events for replay and compliance.",
            "Logging only final answers without doc IDs fails audits.",
            """## Audit Trails

Log `query_id`, `user_id`, `retrieved_doc_ids`, `model_version`, `timestamp` as JSONL. Regulators need evidence bundles, not paraphrased answers.""",
            """import json, uuid
from datetime import datetime, timezone
AUDIT_PATH = "/tmp/orion_rag_audit.jsonl"
def log_retrieval(user, query, doc_ids):
    rec = {"event":"retrieval","query_id":str(uuid.uuid4()),"user_id":user,"query":query,"doc_ids":doc_ids,"ts":datetime.now(timezone.utc).isoformat()}
    with open(AUDIT_PATH,"a") as f: f.write(json.dumps(rec)+"\\n")
    return rec
open(AUDIT_PATH,"w").close()
""",
            """r = HybridRetriever(DOCUMENTS)
for q in list(EVAL_QUERIES.keys())[:2]:
    ids = [d["id"] for d in r.hybrid_search(q, 3)]
    rec = log_retrieval("analyst-42", q, ids)
    print(rec["query_id"][:8], ids)""",
            """print("FAILURE: log query text only — cannot replay retrieval set")""",
            "33_cost_monitoring.ipynb", 30,
            setup=SETUP_BASE,
            eval_code="print('Highest cost query:', max(rows)[1][:40])",
        ),
        NotebookSpec(
            33, "33_cost_monitoring.ipynb", "Cost Monitoring", "Usage Tracking",
            "Estimate per-query $ from embed + LLM token proxies.",
            "Ignoring $/query breaks unit economics at scale.",
            """## Unit Economics

$$\\text{cost} \\approx C_{embed} N_{embed} + C_{in} N_{in} + C_{out} N_{out}$$

Rank Orion queries by estimated cost; cap expensive multi-query paths.""",
            """C_EMBED,C_IN,C_OUT = 0.00002,0.00015,0.0006
def estimate_cost(q, n_docs=3, out_tok=150):
    emb = len(q.split()) + n_docs*120
    return emb/1000*C_EMBED + (emb+n_docs*120)/1000*C_IN + out_tok/1000*C_OUT
rows = [(estimate_cost(q), q) for q in list(EVAL_QUERIES.keys())+list(EVAL_QUERIES_EXTENDED.keys())[:2]]
rows.sort(reverse=True)
""",
            """for c,q in rows:
    print(f"${c:.6f}  {q[:50]}")""",
            """q="dashboard issue"
print(f"1x ${estimate_cost(q):.5f} vs 5-rewrite ${estimate_cost(q)*5+0.002:.5f}")""",
            "34_data_governance.ipynb", 30,
            setup=SETUP_HYBRID,
        ),
        NotebookSpec(
            34, "34_data_governance.ipynb", "Data Governance", "Lineage and Privacy",
            "Attach corpus version and index build IDs to every retrieval snapshot.",
            "Answers without lineage cannot be reproduced after model changes.",
            """## Lineage IDs

Track `corpus_version`, `index_build_id`, `retrieval_snapshot_id`. When compliance asks why the bot answered X on March 3, replay the snapshot.""",
            """import hashlib
INDEX_BUILD = {"index_build_id":"hybrid-minilm-v1","embedding_model":"all-MiniLM-L6-v2","corpus_version": hashlib.sha256("".join(d["id"] for d in DOCUMENTS).encode()).hexdigest()[:12]}
print(INDEX_BUILD)
""",
            """q = list(EVAL_QUERIES.keys())[0]
docs = retriever.hybrid_search(q, 3)
snap = {"doc_ids":[d["id"] for d in docs], "snapshot_id": hashlib.sha256((q+"".join(d["id"] for d in docs)).encode()).hexdigest()[:12], **INDEX_BUILD}
print(snap)""",
            """print("FAILURE: stale index after doc delete — wrong policy answer")""",
            "35_multimodal_rag.ipynb", 30,
        ),
    ]
