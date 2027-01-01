# ORION Solution Blueprint (OSB) — <Project / System Name>

- **Blueprint ID:** `OSB-000`
- **Version / Date:** `v0.1` · `YYYY-MM-DD`
- **Status:** `PLANNED | APPROVED | IN_PROGRESS | COMPLETED | VALIDATED` *(Work namespace — `references/operating-principles.md`)*
- **Owner:** `solution-architect`
- **Upstream Sources:** `<BA Project Context Brief / RTM / BRD / PRD / D-000 / user inputs>`
- **Reviewer:** `quality-reviewer` *(independent review pending / disposition)*

> **Evidence Labels:** Uses canonical labels from `references/operating-principles.md` §Status vocabulary — **Evidence:** `VERIFIED` · `USER_PROVIDED` · `INFERRED` · `ASSUMPTION` · `UNKNOWN` · `BLOCKED` — and **extends canonical set with:** `REQUIRES CONFIRMATION` (Evidence namespace, for gaps needing stakeholder sign-off before design freeze). Decision state `PROPOSED` comes from the canonical **Decision** namespace. Never fabricate requirements, costs, capacities, or decisions.
>
> **Conditional Sections:** Keep numbering stable. Mark inapplicable sections `N/A — <reason>` instead of padding boilerplate.

---

## 1. Executive Summary

Concise decision-ready summary: business objective, recommended solution approach, major trade-offs, high-level roadmap, key risks, and decisions required from stakeholders.

## 2. Business Context and Objectives

- **Problem / Opportunity:** `<source-cited statement>` `[VERIFIED | USER_PROVIDED]`
- **Primary Objective (`D-000`):** ...
- **Stakeholders & Target Users:** ...
- **Success Signals / KPIs:** ...
- **Scope vs Explicit Non-Goals:** ...

## 3. Requirements Analysis

- **Input Artifacts & Extraction Status:** `<manifest / BA brief / degraded or NEEDS_OCR gaps>`
- **Key Assumptions:** ... `[ASSUMPTION]`
- **Constraints (Budget, Timeline, Regulatory, Org, Tech):** ...
- **Missing Requirements / Gaps:** ... `[UNKNOWN | REQUIRES CONFIRMATION]`
- **Open Conflicts (never resolved silently):** | Conflict ID | Position A (source) | Position B (source) | Status | Resolution Question |
- **External & Technical Dependencies:** ...

## 4. Functional Requirements

| Req ID | Description | Priority | Source & Location | Evidence Label | Status |
|---|---|---|---|---|---|
| `FR-001` | ... | `Must / Should / Could` | `<doc § / D-000>` | `VERIFIED` | `Open / Confirmed` |

## 5. Non-Functional Requirements

| NFR ID | Category | Target / Threshold | Measurement Method | Evidence Label |
|---|---|---|---|---|
| `NFR-001` | Throughput / Latency / Availability / RPO-RTO / Security / Cost / Compliance | `<value or UNKNOWN>` | ... | `VERIFIED | UNKNOWN | REQUIRES CONFIRMATION` |

## 6. Business Process Design

Current-state vs target-state workflows, actors, handoffs, exception paths, and business rules. Mark `N/A — <reason>` if unchanged.

## 7. Solution Architecture

Selected architectural style (simplest sufficient baseline justified), high-level solution strategy, major cross-domain design principles, and summary of alternatives rejected.

## 8. System Context and Component Architecture

- **C4 L1 System Context / L2 Container / L3 Component** (only levels required by scope).
- **Component Responsibilities & Boundaries:** | Component | Responsibility | Tech | Status (`VERIFIED / NOT PROVISIONED`) | Owner Agent |
- **Diagram IR References:** `<path to validated JSON IR for skills/architecture-diagrams/scripts/render_diagram.py>`

## 9. Technology Stack Evaluation

| Criterion | Weight | Option A (Simplest baseline) | Option B | Option C | Evidence / Source |
|---|---:|---:|---:|---:|---|
| NFR fit | 25% | ... | ... | ... | ... |
| Security & compliance | 20% | ... | ... | ... | ... |
| Operational complexity & team fit | 20% | ... | ... | ... | ... |
| Total cost (build + run) | 20% | ... | ... | ... | ... |
| Reversibility / exit risk | 15% | ... | ... | ... | ... |
| **Weighted Score** | **100%** | **...** | **...** | **...** | ... |

## 10. Data Architecture

Data domains, ownership, ingestion/batch/streaming flows, schemas/grain, storage classes, data quality gates, lineage, retention/lifecycle, classification/PII/residency, and backfill/replay strategy. Mark `N/A — <reason>` if no persistent data layer.

## 11. AI/ML Architecture *(Conditional)*

Mark `N/A — no AI/ML component in scope` when unused. Otherwise specify: model/LLM choice and grounding strategy, RAG chunking/retrieval/eval gates, agent/tool schemas & guardrails, feature/label contracts, leakage-safe splits, baseline comparison, serving latency/cost budget, drift monitoring, and rollback.

## 12. Infrastructure and Deployment Architecture

Environments (dev/staging/prod), regions/zones, compute/storage/networking topology, IaC, CI/CD pipeline, observability (logs, metrics, traces, SLO alerts), scaling ceilings, backup/restore, and rollout/canary/rollback path. Execution owned by `platform-engineer`.

## 13. Security Architecture

Trust boundaries, identity/authn/authz model, least-privilege IAM, encryption (transit/at rest), secret-manager references (**never inline secret values**), egress controls, untrusted-input handling, audit logging, and threat-model links (`security-review`).

## 14. API and Integration Design

Internal/external interfaces, protocols, versioning, auth, schemas/contracts, idempotency, rate limits, timeouts/retries/backoff, error taxonomy, and DLQ/compensation behavior. Mark `N/A — <reason>` if standalone.

## 15. Implementation Roadmap

| Phase | Workstream | Specialist Owner | Dependencies | Key Deliverables / Milestone | Handoff Packet ID |
|---|---|---|---|---|---|
| Phase 1 | ... | `software-engineer` / `data-engineer` / ... | ... | ... | `TP-001` |

*Handoffs use the canonical 10-field Task Packet (`references/agent-delegation-contract.md`).*

## 16. Resource and Cost Estimation

One-time build effort and recurring infra/licensing/API/token cost drivers (low / base / high ranges). Mark unverified vendor quotes or pricing **`UNKNOWN`** — never fabricate exact prices.

## 17. Risk Assessment

| Risk ID | Severity (`P0`–`P3`) | Category | Description & Impact | Mitigation / Contingency | Owner |
|---|---|---|---|---|---|
| `RSK-001` | `P1` | Technical / Security / Cost / Schedule | ... | ... | ... |

## 18. Architecture Decision Records

| ADR ID | Title | Status | Domain | Related `D-xxx` / Reqs | Supersedes / By | Approver |
|---|---|---|---|---|---|---|
| `ADR-001` | ... | `PROPOSED` | ... | `D-001`, `NFR-001` | — | Pending |

*Individual ADRs use the single canonical template: `templates/adr.md`.*

## 19. Requirements Traceability Matrix

| Req ID | Business Goal | Component(s) | ADR(s) | Workstream / Task Packet | Acceptance Test / Signal | Evidence Status |
|---|---|---|---|---|---|---|
| `FR-001` | ... | ... | `ADR-001` | `TP-001` | ... | `PROPOSED / VERIFIED` |

## 20. Acceptance Criteria

Measurable, testable exit criteria governing Gate B implementation acceptance and independent `quality-reviewer` sign-off (linking functional tests, NFR verification, security checks, observability checks, documentation, and rollback readiness).
