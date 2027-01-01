---
name: architecture-quality-review
description: Use when independently evaluating a system architecture, ORION Solution Blueprint (OSB), ADR set, or major redesign/migration across security, reliability, availability, scalability, performance, maintainability, observability, interoperability, cost, recoverability, SPOF, coupling, and technical debt.
---

# Architecture Quality Review

Owner agent: **`quality-reviewer`** (independent, read-only). `solution-architect` may consult this checklist for pre-flight self-checks, **never** to self-approve or replace independent review.

Extends `code-review-cycle` (implementation diffs) and pairs with `security-review` (threats, trust boundaries, supply chain, insecure defaults) for architecture-level artifacts.

## 1. Non-Negotiable Independence Rule

- Reviewer **must not modify** the architecture, OSB, ADR, or code under review.
- Every finding carries a canonical severity from `skills/orion/references/operating-principles.md` §Severity scale (**`P0`**, **`P1`**, **`P2`**, **`P3`**), exact `path:line` or section citation, evidence/reasoning, and recommended remediation owner.
- Never issue an unsupported "LGTM". Always report **checks performed**, **checks not performed (and why)**, **residual risk**, and an explicit **disposition** (`approved` / `approved with non-blocking follow-ups` / `changes required`).

## 2. 13-Dimension Architecture Review Checklist

| # | Dimension | What to verify | Typical `P0`/`P1` failure |
|---|---|---|---|
| 1 | **Security** | Trust boundaries, authn/authz, least-privilege IAM, encryption, secret-manager refs, untrusted-input guards | Public internal store, inlined secret, missing authz boundary |
| 2 | **Reliability** | Timeouts, retries with backoff/jitter, circuit breakers, idempotency, DLQ/poison handling | Unbounded retry storm, non-idempotent write/backfill |
| 3 | **Availability** | SLO targets grounded in business need, multi-AZ/failover match, graceful degradation | Claimed 99.95% SLO with single-node database |
| 4 | **Scalability** | Bottlenecks at current vs 12-month peak load, partitioning, stateless vs stateful scaling | Unbounded fan-out, hot partition, no autoscaling cap |
| 5 | **Performance** | End-to-end p50/p95/p99 hop budgets, N+1 queries, caching correctness, payload sizing | Missing latency budget on critical path |
| 6 | **Maintainability** | Clean module boundaries, simplest sufficient style, clear ownership, testability | Speculative microservices for a small team |
| 7 | **Observability** | Structured logs, metrics, traces, correlation IDs, SLO burn alerts, runbooks | No signal to detect silent data/model/API failure |
| 8 | **Interoperability** | Versioned API/data contracts, schema evolution, backward compatibility, standard protocols | Breaking schema change without versioning/migration |
| 9 | **Cost efficiency** | Unit cost drivers, egress/token/compute ceilings, budget alerts, idle scaling | Uncapped LLM/autoscaling cost with `UNKNOWN` ceiling |
| 10 | **Recoverability** | RPO/RTO alignment, backup/snapshot strategy, restore test cadence, rollback path | Unverified backup or irreversible migration without rollback |
| 11 | **Single points of failure (SPOF)** | Inventory of single nodes, single credentials, single region/vendor dependencies | Undocumented SPOF contradicting stated availability |
| 12 | **Architectural coupling** | Shared mutable DBs, cyclic dependencies, deep sync call chains (>3 hops), leaky DTOs | Distributed monolith / hidden runtime coupling |
| 13 | **Technical debt** | Explicitly logged shortcuts, exit criteria, maintenance owner, ADR linkage | Unrecorded debt or missing deprecation path |

## 3. Traceability & Honesty Gates

Verify alongside the 13 dimensions:
- Every critical Business Requirement (`FR-xxx`/`NFR-xxx`) maps to a component, workstream, and measurable acceptance criterion in OSB §19–§20.
- No fabricated metrics, pricing, benchmarks, or unstated requirements appear as `VERIFIED`.
- Unverified claims carry `INFERRED`, `ASSUMPTION`, `UNKNOWN`, `BLOCKED`, or `REQUIRES CONFIRMATION`.
- Every material choice links to a `PROPOSED` or `ACCEPTED` ADR (`orion/templates/adr.md`) with ≥2 options and rollback/exit criteria.
- Proposed/unbuilt components in diagrams are labeled `NOT PROVISIONED`.
- No `.env*` values, API keys, tokens, or real credentials appear anywhere.

## 4. Finding Output Format

```markdown
### Review Summary
- **Artifact(s) reviewed:** <paths>
- **Disposition:** `approved | approved with non-blocking follow-ups | changes required`
- **Residual risk:** <plain statement>

### Findings (`P0`–`P3`)
| ID | Severity | Dimension | Location (`path:line` / §) | Evidence & Impact | Remediation Owner |
|---|---|---|---|---|---|
| AR-001 | `P1` | SPOF | `osb.md §8` | ... | `solution-architect` |

### Checks Performed / Not Performed
- **Performed:** ...
- **Not performed (and why):** ...
```

## 5. Stop & Escalate

- `P0` or `P1` finding detected -> escalate to ORION before Gate B execution.
- Artifact unreadable, incomplete, or host denies read -> report `BLOCKED` (never wrap/retry).
- Never edit or patch files during review; remediation returns to `solution-architect` or the owning specialist.

## Anti-Patterns

- Issuing an unsupported "LGTM" without checking all 13 dimensions or listing checks not performed.
- Editing architecture, OSB, ADR, or code files during an independent read-only review.
- Inflating unverified hypotheses to `P0`/`P1` without `path:line`/section evidence.
- Treating fabricated cost, latency, or SLA figures as `VERIFIED`.

## Output Artifact

Severity-ranked (`P0`–`P3`) read-only architecture review report covering the 13 dimensions, traceability/honesty checks, checks not performed, residual risk, and explicit disposition.
