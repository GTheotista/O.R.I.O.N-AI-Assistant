# Architectural Patterns, NFRs & Technology Trade-Offs

On-demand reference for `solution-architecture`. Adapts decision rubrics from `alirezarezvani/claude-skills` (`engineering-team/skills/senior-architect`) and `Jeffallan/claude-skills` (`skills/architecture-designer`). Load only when selecting patterns, storage, scaling strategy, or evaluating technologies.

## 1. Architectural Style Selection Matrix

Always evaluate the simplest style first (`Modular Monolith` or `Serverless/Managed Service`) before adding network hops, distributed transactions, or operational overhead.

| Style | Best when | Avoid when | Key failure mode |
|---|---|---|---|
| **Modular Monolith** | Small/medium team, evolving domain boundaries, strong ACID needs, low-to-moderate scale | Independent high-frequency scaling or strict polyglot isolation is proven necessary | Blurred module boundaries / "big ball of mud" |
| **Event-Driven (Async)** | Decoupled workflows, bursty ingestion, auditability, fan-out consumers | Strict synchronous read-after-write UX with simple request/response | Event ordering bugs, poison messages, duplicate delivery (enforce idempotency keys + DLQ) |
| **Microservices** | Multiple autonomous teams, proven independent deploy/scale bottlenecks, mature CI/CD + observability | Small team, unclear domain boundaries, early MVP | Distributed monolith, tail-latency amplification, partial failures |
| **Layered / Hexagonal (Ports & Adapters)** | Testable business core isolated from DB/API/LLM adapters | Trivial CRUD scripts | Over-abstraction of single-use interfaces |
| **Batch / Lakehouse / Medallion** | Analytical workloads, historical reprocessing, ML features, DQ gates (hand off to `data-engineer`) | Sub-second transactional lookups | Silent schema drift, non-idempotent backfills |
| **RAG / Agentic Pipeline** | Grounded Q&A, tool-augmented workflows with explicit guardrails (hand off to `ai-engineer`) | Deterministic rules/SQL can answer directly | Unbounded tool loops, prompt injection, hallucinated citations |

## 2. Database & Storage Selection Rubric

| Workload characteristic | Default candidate class | Key trade-off to document in ADR |
|---|---|---|
| Relational integrity, joins, ACID transactions | RDBMS (e.g. PostgreSQL / MySQL) | Write scaling ceiling & connection pooling vs strong consistency |
| Analytical aggregations, wide scans, time-travel | Columnar Warehouse / Lakehouse | Scan cost/partitioning vs OLTP latency |
| Flexible documents, bounded aggregates, simple lookups | Document Store | Denormalization/consistency burden vs schema velocity |
| High-throughput ephemeral cache / rate limiting / locks | In-memory Key-Value | Memory cost, eviction policy, thundering herd vs latency drop |
| Semantic similarity retrieval (RAG) | Relational vector extension (e.g. pgvector) or managed vector store | Operational simplicity (co-located metadata filtering) vs massive index scale |
| Large blobs, raw files, backups, model artifacts | Object Storage | Access lifecycle/retention, egress cost vs durability |
| Event log / replayable stream | Append-only Log / Managed Queue | Replay retention & consumer group ops vs simple task queue |

*Rule:* Never recommend a vendor or managed SKU's pricing, quota, or regional availability without verified current evidence (`research-analyst`). Mark unverified numbers `UNKNOWN`.

## 3. NFR & Scalability Checklist

Capture measurable targets (or mark `UNKNOWN` / `REQUIRES CONFIRMATION` and escalate) before freezing design:

- **Load & growth:** current vs 12-month peak RPS/TPS, concurrent users, payload size, read:write ratio, burst factor.
- **Latency:** p50, p95, p99 end-to-end budgets broken down by hop (client -> gateway -> compute -> DB/LLM).
- **Availability & resilience:** target SLO (e.g. 99.5% vs 99.95%), single-point-of-failure inventory, timeout/retry/circuit-breaker/backoff budgets, graceful degradation.
- **Recovery:** RPO (max acceptable data loss), RTO (max acceptable downtime), backup restore test cadence.
- **Data & privacy:** classification (public/internal/confidential/regulated), PII/residency rules, retention/deletion lifecycle, audit logging.
- **Security:** identity & authn/authz boundary, least-privilege IAM, network ingress/egress, secret-manager references (no inlined secrets).
- **Cost & quota:** unit cost driver (per 1k requests, per GB stored, per 1M tokens), ceiling, hard alerts/rate limits.
- **Operability & team fit:** logs/metrics/traces schema, SLO burn alerts, rollout/rollback mechanism, on-call cognitive load.

## 4. Weighted Technology Evaluation Matrix

Use weights agreed with stakeholders (sum = 100%). Cite evidence for each score; do not invent benchmarks.

```markdown
| Criterion | Weight | Option A (Simplest baseline) | Option B | Option C | Evidence / Source |
|---|---:|---:|---:|---:|---|
| NFR fit (perf / reliability / scale) | 25% | 1-5 | 1-5 | 1-5 | verified metric / `UNKNOWN` |
| Security, privacy & compliance | 20% | 1-5 | 1-5 | 1-5 | control mapping |
| Operational complexity & team fit | 20% | 1-5 | 1-5 | 1-5 | stack familiarity |
| Total cost (build + run + egress) | 20% | 1-5 | 1-5 | 1-5 | estimate / `UNKNOWN` |
| Reversibility / exit risk | 15% | 1-5 | 1-5 | 1-5 | migration cost note |
| **Weighted Score** | **100%** | **x.xx** | **x.xx** | **x.xx** | **sensitivity note** |
```

## 5. Dependency, Coupling & Cloud Readiness Checks

- **Coupling:** flag cyclic module dependencies, shared mutable databases across services, synchronous call chains >3 hops, and leaky internal DTOs.
- **Cloud architecture blueprint:** explicit region/zone topology, stateless compute vs stateful stores, IAM service-identity separation per workload, zero public ingress to internal stores, autoscaling min/max bounds (cost ceiling), IaC reproducibility, and canary/rollback path (execution handed to `platform-engineer`).
