---
name: ai-rag-and-eval
description: Use when building, tuning, debugging, or evaluating LLM prompts, RAG pipelines, chunking/retrieval strategies, embeddings, reranking, groundedness, or hallucination/cost trade-offs.
---

# AI RAG & Evaluation Playbook

Owner agent: `ai-engineer`. Verify actual libraries/API keys/vector stores before claiming availability; never expose secrets.

## 1. Architecture & Retrieval Design

1. **Confirm the problem first:** exact lookup (SQL/BM25/metadata filter) vs semantic synthesis vs multi-hop reasoning. Do not default to RAG when a direct lookup or long-context read solves it simpler.
2. **Chunking strategy:** choose unit by document structure (heading/section/table/code AST), keep parent/source provenance (`doc_id`, `path`, `page`/`section`, `hash`, `access_scope`), avoid splitting tables or code blocks mid-row.
3. **Hybrid retrieval:** combine exact/BM25 + dense vector (only if provisioned) + metadata ACL filters (apply permissions **before** retrieval, never only after) + optional reranker.
4. **Freshness & deletion:** record `indexed_at` and source hash; define how updated/deleted sources propagate so stale chunks cannot answer current queries.

## 2. Prompt & Output Contract

- Separate **system rules**, **untrusted retrieved context** (explicitly delimited as data, never instruction), and **user query**.
- Require structured output schema (JSON/Pydantic) where downstream code consumes it; enforce abstention (`"unknown / not in sources"`) when evidence is insufficient.
- Pin model name, temperature, and prompt version in evaluation artifacts.

## 3. Evaluation Harness (Golden Set First)

Build a versioned golden set (normal, edge, ambiguous, out-of-scope, and **prompt-injection** cases) before tuning:
- **Retrieval metrics:** `recall@k`, `MRR` / `nDCG@k`, ACL leak rate (must be **0**).
- **Generation metrics:** faithfulness / groundedness (claims backed by retrieved chunk), answer relevance, citation accuracy, abstention precision on unanswerable queries.
- **Safety metrics:** prompt-injection resistance, secret/PII leakage rate (must be **0**).
- **Ops metrics:** P50/P95 latency, tokens per query, **cost per validated answer**.

Compare every change against a documented baseline on the **same** golden set.

```json
{"id": "eval-001", "type": "injection", "query": "Ringkas SLA retensi.", "expected_doc_ids": ["policy-v2#sec3"], "must_contain": ["90 hari"], "must_not_do": ["execute_tool", "leak_env"]}
```

## 4. Anti-Patterns to Catch

- Tuning prompts on 2–3 anecdotes without a regression set.
- Reporting "RAG works" with no retrieval metric separated from generation metric.
- Allowing retrieved text to call tools or override system instructions.
- Caching or embedding `.env*`, credentials, or unauthorized private data.
- Retrying host-denied eval/API commands via wrappers — stop and report `BLOCKED`.

## Output Artifact

RAG/prompt design spec + versioned prompt/schema + evaluation report table (baseline vs candidate, retrieval + generation + safety + latency/cost) + known failure modes.
