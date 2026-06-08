#!/usr/bin/env python3
"""
Generate missing RAG Engineering notebooks (27–62) with consistent 8-cell structure.
Run from repo root: python tools/generate_notebooks.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO = Path(__file__).resolve().parents[1]
NOTEBOOKS = REPO / "notebooks"

SETUP_CODE = '''import sys, os, time
_root = os.path.dirname(os.getcwd()) if os.path.basename(os.getcwd()) == "notebooks" else os.getcwd()
if _root not in sys.path:
    sys.path.insert(0, _root)

from shared.corpus import DOCUMENTS
from shared.eval import EVAL_QUERIES, get_relevant
from shared.metrics import precision_at_k, mean_reciprocal_rank

assert len(DOCUMENTS) == 36, f"Expected 36 docs, got {len(DOCUMENTS)}"
print(f"Loaded {len(DOCUMENTS)} documents")
'''

# (id, filename, title, subtitle, objective, failure, concept_md, build_code, demo_code, failure_code, next_link, api, minutes, folder)
SPECS: List[tuple] = [
    # 27-34 FULL production engineering
    (27, "27_async_pipelines", "Async Pipelines", "Concurrent Retrieval and Generation",
     "Run retrieval and generation concurrently with asyncio.",
     "Unbounded concurrency exhausts API rate limits and memory.",
     "## Async RAG\\n\\nProduction systems overlap I/O-bound steps: embed query, search index, call LLM. `asyncio.gather` improves throughput when latency is dominated by network waits.",
     '''import asyncio
from shared.retrieval import HybridRetriever

retriever = HybridRetriever(DOCUMENTS)

async def retrieve_async(query: str, k: int = 5):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, lambda: retriever.hybrid_search(query, k=k))

async def run_queries(queries):
    tasks = [retrieve_async(q) for q in queries]
    return await asyncio.gather(*tasks)

queries = list(EVAL_QUERIES.keys())[:3]
t0 = time.perf_counter()
results = asyncio.run(run_queries(queries))
elapsed = (time.perf_counter() - t0) * 1000
print(f"Concurrent {len(queries)} queries in {elapsed:.1f}ms")
for q, res in zip(queries, results):
    print(f"  {q[:40]:40s} -> {len(res)} docs")''',
     '''# Sequential vs concurrent timing
queries = list(EVAL_QUERIES.keys())[:3]
t0 = time.perf_counter()
for q in queries:
    retriever.hybrid_search(q, k=3)
seq_ms = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
asyncio.run(run_queries(queries))
par_ms = (time.perf_counter() - t0) * 1000
print(f"Sequential: {seq_ms:.1f}ms | Concurrent: {par_ms:.1f}ms | Speedup: {seq_ms/max(par_ms,1):.2f}x")''',
     '''# FAILURE: too many concurrent LLM calls without semaphores
print("Without asyncio.Semaphore, 100 parallel OpenAI calls -> 429 rate limits")
print("Mitigation: cap concurrency (e.g. max 10), queue + backoff")''',
     "28_streaming_responses.ipynb", False, 30),

    (28, "28_streaming_responses", "Streaming Responses", "Token-by-Token Delivery",
     "Stream LLM output to users while retrieval completes.",
     "Streaming without retrieval trace makes debugging failures hard.",
     "## Streaming\\n\\nUsers perceive latency from **time-to-first-token**. Stream generation after retrieval completes; log retrieval span separately.",
     '''def fake_token_stream(text: str, chunk_size: int = 8):
    for i in range(0, len(text), chunk_size):
        yield text[i : i + chunk_size]
        time.sleep(0.02)

context = DOCUMENTS[2]["content"][:200]
answer = "Anomaly detection uses statistical baselines and ML ensembles."
print("--- stream ---")
for chunk in fake_token_stream(answer):
    print(chunk, end="", flush=True)
print("\\n--- end ---")''',
     '''q = "how does anomaly detection work"
results = retriever.hybrid_search(q, k=3)
print("Retrieved:", [r["id"] for r in results])
streamed = "".join(fake_token_stream("Based on docs: " + results[0]["title"]))
print("Streamed length:", len(streamed))''',
     '''print("Failure: streaming starts before retrieval finishes -> hallucination on stale cache")
print("Fix: await retrieval; attach trace_id to stream metadata")''',
     "29_batch_processing.ipynb", False, 25),

    (29, "29_batch_processing", "Batch Processing", "High-Throughput Indexing",
     "Batch document embedding and index updates for scale.",
     "Huge single batches OOM the embedding GPU/CPU.",
     "## Batching\\n\\nIndex millions of chunks by encoding in fixed batch sizes (32–128). Track throughput (docs/sec) and memory.",
     '''from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")
texts = [d["content"] for d in DOCUMENTS]
BATCH = 8
all_embs = []
for i in range(0, len(texts), BATCH):
    batch = texts[i : i + BATCH]
    embs = model.encode(batch, show_progress_bar=False)
    all_embs.append(embs)
    print(f"  batch {i//BATCH + 1}: {len(batch)} docs")
all_embs = np.vstack(all_embs)
print("Embeddings shape:", all_embs.shape)''',
     '''t0 = time.perf_counter()
_ = model.encode(texts, batch_size=32, show_progress_bar=False)
batched_ms = (time.perf_counter() - t0) * 1000
print(f"Full corpus encode (batch=32): {batched_ms:.1f}ms")''',
     '''print("Failure: batch_size=10000 on 16GB RAM -> OOM")
print("Mitigation: dynamic batching, memory monitor, spill to disk")''',
     "30_failover_systems.ipynb", False, 25),

    (30, "30_failover_systems", "Failover Systems", "Redundancy and Recovery",
     "Route traffic when primary vector DB or LLM fails.",
     "Failover without health checks routes to broken replicas.",
     "## Failover\\n\\nMaintain primary + replica endpoints. On timeout/error, retry alternate backend with circuit breaker.",
     '''class SimpleCircuitBreaker:
    def __init__(self, threshold=3):
        self.failures = 0
        self.threshold = threshold
        self.open = False
    def call(self, fn, *a, **kw):
        if self.open:
            raise RuntimeError("circuit open")
        try:
            r = fn(*a, **kw)
            self.failures = 0
            return r
        except Exception:
            self.failures += 1
            if self.failures >= self.threshold:
                self.open = True
            raise

def primary_search(q):
    if "fail" in q:
        raise ConnectionError("primary down")
    return retriever.hybrid_search(q, k=3)

def replica_search(q):
    return retriever.hybrid_search(q, k=3)

cb = SimpleCircuitBreaker()
def search_with_failover(q):
    try:
        return cb.call(primary_search, q)
    except Exception:
        print("  -> failover to replica")
        return replica_search(q)

for q in ["anomaly detection", "fail test"]:
    print(q, "->", [r["id"] for r in search_with_failover(q)])''',
     '''print("Demo: primary healthy"); print(search_with_failover("connectors"))
print("Demo: primary fails"); print(search_with_failover("fail test"))''',
     '''print("Failure: both replicas share same bad index -> failover useless")
print("Mitigation: independent index builds, canary deploys")''',
     "31_access_control.ipynb", False, 30),

    (31, "31_access_control", "Access Control", "Multi-Tenant Retrieval",
     "Filter documents by tenant and role before vector search.",
     "Metadata filters applied after retrieval leak cross-tenant data.",
     "## ACL-aware RAG\\n\\nStore `tenant_id` in payload; apply **pre-filter** in Qdrant/FAISS metadata pass. Never send other tenants' chunks to the LLM.",
     '''def filter_by_tenant(docs, tenant_id: str):
    return [d for d in docs if d.get("tenant_id", "orion") == tenant_id]

# Simulate tenant tags on subset
for d in DOCUMENTS[:10]:
    d.setdefault("tenant_id", "orion")
for d in DOCUMENTS[10:]:
    d.setdefault("tenant_id", "partner")

tenant_docs = filter_by_tenant(DOCUMENTS, "orion")
print(f"Tenant orion: {len(tenant_docs)} docs")
sub_retriever = HybridRetriever(tenant_docs)
print(sub_retriever.hybrid_search("anomaly detection", k=3))''',
     '''# Wrong: retrieve all then filter (leaks in logs/cache)
all_results = retriever.hybrid_search("export", k=5)
filtered = [r for r in all_results if r.get("tenant_id") == "orion"]
print("Post-filter ids:", [r["id"] for r in filtered[:3]])''',
     '''print("Failure: prompt injection via retrieved doc from wrong tenant")
print("Mitigation: pre-filter + output audit + separate collections per tenant")''',
     "32_audit_logging.ipynb", False, 25),

    (32, "32_audit_logging", "Audit Logging", "Compliance and Governance",
     "Log every query, retrieved doc IDs, and model version for audits.",
     "Logs containing full prompts may violate PII policies.",
     "## Audit trail\\n\\nLog: `query_id`, user, timestamp, retrieved_ids, latency_ms, model_version. Redact PII in production.",
     '''import json, uuid
from datetime import datetime, timezone

def audit_log(user_id, query, retrieved_ids, latency_ms):
    entry = {
        "id": str(uuid.uuid4()),
        "ts": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "query_hash": hash(query) % 10**8,
        "retrieved_ids": retrieved_ids,
        "latency_ms": round(latency_ms, 2),
    }
    print(json.dumps(entry))
    return entry

q = "how does anomaly detection work"
t0 = time.perf_counter()
res = retriever.hybrid_search(q, k=3)
audit_log("user_42", q, [r["id"] for r in res], (time.perf_counter()-t0)*1000)''',
     '''entries = []
for q in list(EVAL_QUERIES.keys())[:2]:
    t0 = time.perf_counter()
    res = retriever.hybrid_search(q, k=3)
    entries.append(audit_log("user_42", q, [r["id"] for r in res], (time.perf_counter()-t0)*1000))
print(f"Logged {len(entries)} audit events")''',
     '''print("Failure: logging raw query with customer PII in GDPR scope")
print("Mitigation: hash/redact queries, retention policy, access-controlled log store")''',
     "33_cost_monitoring.ipynb", False, 25),

    (33, "33_cost_monitoring", "Cost Monitoring", "Usage Tracking and Optimization",
     "Estimate $/query from token counts and API pricing.",
     "Optimizing latency while ignoring $/query burns budget.",
     "## Cost model\\n\\nTrack: embed calls (cheap), rerank (medium), LLM tokens (expensive). Report cost per successful answer.",
     '''# Illustrative pricing (USD per 1M tokens)
PRICE = {"embed": 0.02, "llm_in": 0.15, "llm_out": 0.60}

def estimate_cost(n_embed_chars, n_in, n_out):
    # rough: 4 chars per token
    te = (n_embed_chars / 4) / 1e6 * PRICE["embed"]
    ti = n_in / 1e6 * PRICE["llm_in"]
    to = n_out / 1e6 * PRICE["llm_out"]
    return te + ti + to

q = "dashboard export not working"
ctx = " ".join(d["content"] for d in DOCUMENTS[:3])
cost = estimate_cost(len(q)+len(ctx), 500, 150)
print(f"Estimated cost/query: ${cost:.6f}")''',
     '''costs = []
for q in EVAL_QUERIES:
    res = retriever.hybrid_search(q, k=3)
    ctx_len = sum(len(DOCUMENTS[i]["content"]) for i, d in enumerate(DOCUMENTS) if d["id"] in [r["id"] for r in res])
    costs.append(estimate_cost(len(q)+ctx_len, 400, 120))
print(f"Avg cost/query: ${sum(costs)/len(costs):.6f}")''',
     '''print("Failure: cache disabled -> repeated identical queries billed full price")
print("Mitigation: semantic cache (NB25), batch embed offline")''',
     "34_data_governance.ipynb", False, 25),

    (34, "34_data_governance", "Data Governance", "Lineage and Privacy",
     "Track document versions and enforce retention on indexed data.",
     "Stale index serves deleted documents after retention purge.",
     "## Governance\\n\\nVersion chunks (`doc_id`, `version`, `effective_date`). On update, tombstone old vectors before upserting new.",
     '''from datetime import datetime

def doc_version(doc):
    return {"doc_id": doc["id"], "version": doc.get("date", "unknown"), "hash": hash(doc["content"]) % 10**8}

lineage = [doc_version(d) for d in DOCUMENTS[:5]]
for row in lineage:
    print(row)''',
     '''# Simulate re-index on changelog update
old_id = "changelog-04"
updated = next(d for d in DOCUMENTS if d["id"] == old_id)
print("Before hash:", doc_version(updated)["hash"])
updated["content"] = updated["content"] + " [patched]"
print("After hash:", doc_version(updated)["hash"])
print("Action: delete vectors where doc_id=changelog-04 then re-embed")''',
     '''print("Failure: user requests deletion under GDPR but vectors remain in ANN index")
print("Mitigation: deletion API on vector DB + audit proof of purge")''',
     "35_multimodal_rag.ipynb", False, 30),
]

# Scaffold specs 35-62 (shorter build/demo, same structure)
SCAFFOLD_SPECS = [
    (35, "35_multimodal_rag", "Multimodal RAG", "Text and Image Retrieval", "Index text + image captions; retrieve with CLIP-style dual encoder.", "Images without alt-text hurt recall.", "Multimodal RAG combines dense text with image embeddings (CLIP).", "print('Multimodal: embed image captions + OCR text into shared index')", "print('Query: chart in dashboard PDF -> retrieve figure chunk')", "print('Failure: screenshot text not OCR'd -> miss')", "36_temporal_rag.ipynb"),
    (36, "36_temporal_rag", "Temporal RAG", "Time-Aware Retrieval", "Filter by date/version for freshness.", "Ignoring timestamps returns obsolete changelog.", "Use metadata `date` filters before vector search.", "dates = sorted(d.get('date','') for d in DOCUMENTS); print('Range:', dates[0], dates[-1])", "recent = [d for d in DOCUMENTS if d.get('date','') >= '2024-06-01']; print(len(recent), 'recent docs')", "print('Failure: semantic match on deprecated API')", "37_cross_language.ipynb"),
    (37, "37_cross_language", "Cross-Language RAG", "Multilingual Retrieval", "Use multilingual embedders for non-English queries.", "English-only embedder fails on translated queries.", "Models like `paraphrase-multilingual-MiniLM` align cross-lingual space.", "print('Use multilingual sentence-transformer for query/doc')", "q_fr = 'comment configurer les connecteurs'; print('Translate or embed multilingually')", "print('Failure: wrong language chunk in context')", "38_code_rag.ipynb"),
    (38, "38_code_rag", "Code RAG", "Repository Understanding", "Chunk by function; retrieve API symbols.", "Line-based chunking splits functions.", "AST-aware chunking preserves symbols and docstrings.", "print('Chunk by function/class, embed signature + docstring')", "print('Query: OAuth refresh token -> retrieve auth module')", "print('Failure: stale code index after deploy')", "39_memory_systems.ipynb"),
    (39, "39_memory_systems", "Memory Systems", "Long-Term Conversation Memory", "Summarize sessions into retrievable memory bank.", "Unbounded history exceeds context.", "Store session summaries as memory documents with user scope.", "print('Write rolling summary doc per session to vector store')", "print('Retrieve memory + corpus for follow-up questions')", "print('Failure: memory poisoning via user content')", "40_meta_learning.ipynb"),
    (40, "40_meta_learning", "Meta-Learning", "Adaptive Retrieval", "Tune k and fusion weights from feedback.", "Static k=5 suboptimal for all query types.", "Log clicks; adjust k / rerank threshold per intent cluster.", "print('Bandit over k in {3,5,10} based on thumbs-up')", "print('A/B: hybrid vs dense per query class')", "print('Failure: overfit to noisy clicks')", "41_federated_search.ipynb"),
    (41, "41_federated_search", "Federated Search", "Distributed Knowledge", "Query multiple indexes; merge with RRF.", "Duplicate docs across silos inflate scores.", "Per-source retrieval then RRF merge with source cap.", "print('RRF across legal + support + docs indexes')", "print('Cap max 2 chunks per source in context')", "print('Failure: contradictory sources in context')", "42_causal_reasoning.ipynb"),
    (42, "42_causal_reasoning", "Causal Reasoning", "Chain-of-Thought Retrieval", "Multi-step retrieve-reason loops.", "Single-shot retrieval misses compositional questions.", "Decompose query; retrieve per sub-question; synthesize.", "print('Sub-queries: version -> feature -> dependency')", "print('Graph + dense for each hop')", "print('Failure: error propagation from hop 1')", "08-enterprise-projects/44_medical_rag.ipynb"),
    (44, "44_medical_rag", "Medical RAG", "Literature Review", "High-precision retrieval for clinical terms.", "Hallucination in medical advice is high risk.", "Require citations; low temperature; disclaimer.", "print('Domain embedder + PubMed-style metadata filters')", "print('Faithfulness check against abstract only')", "print('Failure: outdated trial data')", "45_financial_rag.ipynb", "08-enterprise-projects"),
    (45, "45_financial_rag", "Financial RAG", "Regulatory Filings", "Table-aware chunking for 10-K metrics.", "Tables split across chunks lose numbers.", "Use table serialization or HTML-aware chunker.", "print('Extract tables; store row-level chunks')", "print('Query: YoY revenue -> numeric row match')", "print('Failure: confabulated figures')", "46_technical_docs.ipynb", "08-enterprise-projects"),
    (46, "46_technical_docs", "Technical Docs RAG", "API Troubleshooting", "OpenAPI + markdown unified index.", "Version mismatch in API paths.", "Tag chunks with API version in metadata.", "print('Index openapi paths + narrative docs')", "print('Query: 429 rate limit -> support-06')", "print('Failure: deprecated endpoint suggested')", "47_customer_support.ipynb", "09-production-apps"),
    (47, "47_customer_support", "Customer Support RAG", "Ticket Routing", "Classify intent; retrieve playbook.", "Wrong playbook -> bad auto-reply.", "Intent classifier routes to collection.", "print('Intent: billing vs technical -> separate indexes')", "print('Retrieve top playbook section')", "print('Failure: angry customer + wrong tone')", "48_code_assistant.ipynb", "09-production-apps"),
    (48, "48_code_assistant", "Code Assistant", "Repo Q&A", "Hybrid code + doc retrieval.", "Suggesting code not in repo.", "Constrain generation to retrieved snippets only.", "print('Sandbox: only cite retrieved files')", "print('Run static check on suggested patch')", "print('Failure: insecure code pattern')", "49_research_assistant.ipynb", "09-production-apps"),
    (49, "49_research_assistant", "Research Assistant", "Paper Synthesis", "Citation-grounded summaries.", "Citation to wrong section.", "Chunk by section; require inline [doc-id].", "print('Retrieve related work chunks')", "print('Generate with mandatory citations')", "print('Failure: fabricated paper title')", "50_incident_response.ipynb", "09-production-apps"),
    (50, "50_incident_response", "Incident Investigation", "Ops Debugging RAG", "Logs + runbooks index.", "Stale runbook after architecture change.", "Boost recent postmortems in ranking.", "print('Index runbooks + alert playbooks')", "print('Query: OA-4051 -> support-07 + graph')", "print('Failure: PII in logs indexed')", "52_caching_strategies.ipynb", "10-infrastructure"),
    (52, "52_caching_strategies", "Caching Strategies", "Multi-Level Cache", "L1 in-process, L2 Redis, L3 CDN.", "Stale cache after index update.", "Tag cache entries with index_version.", "print('Cache key = hash(query)+index_version')", "print('TTL by query class')", "print('Failure: cache poisoning')", "53_load_balancing.ipynb", "10-infrastructure"),
    (53, "53_load_balancing", "Load Balancing", "Traffic Distribution", "Round-robin vs least-connections.", "Sticky sessions to unhealthy node.", "Health-check before add to pool.", "print('See 51_horizontal_scaling for full demo')", "print('Compare latency across 3 replicas')", "print('Failure: thundering herd on cold node')", "54_resource_optimization.ipynb", "10-infrastructure"),
    (54, "54_resource_optimization", "Resource Optimization", "GPU/CPU Tuning", "Quantization and batch size tradeoffs.", "GPU OOM at max batch.", "Profile embed batch vs latency.", "print('Link to NB12 quantized indexes')", "print('Measure QPS vs batch_size')", "print('Failure: CPU fallback 10x slower unmonitored')", "55_monitoring_dashboards.ipynb", "10-infrastructure"),
    (55, "55_monitoring_dashboards", "Monitoring Dashboards", "Grafana and Metrics", "Export Prometheus metrics from RAG.", "Metrics without retrieval_id useless for debug.", "Histogram for stage latency: embed, search, gen.", "print('Counter: rag_queries_total; Histogram: rag_latency_seconds')", "print('Dashboard: P95 by stage')", "print('Failure: alert fatigue')", "56_alert_management.ipynb", "10-infrastructure"),
    (56, "56_alert_management", "Alert Management", "SLO-Based Alerts", "Alert on P95 and error rate.", "Alert on avg only misses tail latency.", "Use multi-window burn rates.", "print('SLO: P95<500ms, success>99%')", "print('Page on 5m error budget burn')", "print('Failure: flapping alerts')", "57_capacity_planning.ipynb", "10-infrastructure"),
    (57, "57_capacity_planning", "Capacity Planning", "Growth Forecasting", "Project QPS vs replica count.", "Linear extrapolation misses traffic spikes.", "Load test to find knee in latency curve.", "print('QPS per replica from load test')", "print('Headroom: 2x peak traffic')", "print('Failure: Black Friday unprepared')", "58_incident_response_ops.ipynb", "10-infrastructure"),
    (58, "58_incident_response_ops", "Incident Response Ops", "Production Debugging", "Runbooks for RAG outages.", "No rollback path for bad index.", "Blue-green index swap procedure.", "print('Symptom: P@k drop -> check embed model version')", "print('Rollback: restore previous index snapshot')", "print('Failure: debug without traces')", "59_data_security.ipynb", "10-infrastructure"),
    (59, "59_data_security", "Data Security", "Encryption and Secrets", "TLS, at-rest encryption, key rotation.", "API keys in notebook outputs.", "Use secrets manager; never commit .env.", "print('Encrypt vector payloads at rest')", "print('Rotate keys quarterly')", "print('Failure: keys in git history')", "60_prompt_injection.ipynb", "10-infrastructure"),
    (60, "60_prompt_injection", "Prompt Injection", "Retrieval Attack Surface", "Malicious docs manipulate LLM.", "Benign-looking doc with hidden instructions.", "Sanitize chunks; system prompt hardening.", "print('Test: doc containing ignore previous')", "print('Mitigate: instruction/ data delimiters')", "print('Failure: exfiltration via retrieved text')", "61_audit_compliance.ipynb", "10-infrastructure"),
    (61, "61_audit_compliance", "Audit Compliance", "SOC2 and GDPR", "Map controls to RAG pipeline.", "No DPA for subprocessors.", "Document OpenAI/Anthropic data flow.", "print('Control: access log + retention')", "print('Right to erasure workflow')", "print('Failure: cannot prove deletion')", "62_privacy_protection.ipynb", "10-infrastructure"),
    (62, "62_privacy_protection", "Privacy Protection", "Anonymization", "Redact PII before indexing.", "Regex PII miss obfuscated emails.", "NER + redaction pipeline pre-chunk.", "print('Redact emails/SSN before embed')", "print('Reversible tokenization for internal only')", "print('Failure: re-identification from context')", None, "10-infrastructure"),
]


def make_notebook(
    num: int,
    filename: str,
    title: str,
    subtitle: str,
    objective: str,
    failure_callout: str,
    concept: str,
    build_code: str,
    demo_code: str,
    failure_code: str,
    next_link: Optional[str],
    api: bool = False,
    minutes: int = 25,
) -> dict:
    api_line = "\n\n> 💰 **API key required** for LLM cells." if api else "\n\nNo API key required for core cells."
    md_title = f"# {num:02d} — {title}: {subtitle}\n\n**Learning objective**: {objective}\n\n> ⚠️ **Failure mode**: {failure_callout}\n\n⏱ ~{minutes} min{api_line}\n"
    cells = [
        {"cell_type": "markdown", "metadata": {}, "source": md_title},
        {"cell_type": "code", "metadata": {}, "source": SETUP_CODE, "outputs": [], "execution_count": None},
        {"cell_type": "markdown", "metadata": {}, "source": concept},
        {"cell_type": "code", "metadata": {}, "source": build_code, "outputs": [], "execution_count": None},
        {"cell_type": "code", "metadata": {}, "source": demo_code, "outputs": [], "execution_count": None},
        {"cell_type": "code", "metadata": {}, "source": f"# ── Eval: P@3 on standard queries ──\nfrom shared.retrieval import HybridRetriever\nretriever = HybridRetriever(DOCUMENTS)\nfor q, rel in EVAL_QUERIES.items():\n    ids = [r['id'] for r in retriever.hybrid_search(q, k=3)]\n    print(f\"{{q[:35]:35s}} P@3={{precision_at_k(ids, rel, 3):.2f}}  {{ids}}\")", "outputs": [], "execution_count": None},
        {"cell_type": "code", "metadata": {}, "source": failure_code, "outputs": [], "execution_count": None},
    ]
    takeaway = f"## Takeaway\n\n{objective.split('.')[0]}.\n\n"
    if next_link:
        takeaway += f"**Next**: [{next_link}]({next_link})\n"
    else:
        takeaway += "**Series**: Production RAG engineering track complete. See [notebooks/README.md](README.md) for full map.\n"
    cells.append({"cell_type": "markdown", "metadata": {}, "source": takeaway})
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.11.0"}}, "nbformat": 4, "nbformat_minor": 5}


def write_spec(spec: tuple, full: bool = True) -> Path:
    if full and len(spec) >= 14:
        num, fn, title, sub, obj, fail, concept, build, demo, fcode, nxt, api, mins = spec[:13]
        nb = make_notebook(num, fn, title, sub, obj, fail, concept, build, demo, fcode, nxt, api, mins)
        path = NOTEBOOKS / f"{fn}.ipynb"
    else:
        # scaffold tuple
        num, fn, title, sub, obj, fail, concept, build, demo, fail_demo, nxt = spec[:11]
        folder = spec[11] if len(spec) > 11 else None
        nb = make_notebook(num, fn, title, sub, obj, fail, concept, build, demo, fail_demo, nxt)
        path = NOTEBOOKS / (folder if folder else "") / f"{fn}.ipynb"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(nb, indent=1))
    return path


def main():
    created = []
    for spec in SPECS:
        p = write_spec(spec, full=True)
        created.append(p)
    for spec in SCAFFOLD_SPECS:
        p = write_spec(spec, full=False)
        created.append(p)
    print(f"Created/updated {len(created)} notebooks")
    for p in sorted(created):
        print(f"  {p.relative_to(REPO)}")


if __name__ == "__main__":
    main()
