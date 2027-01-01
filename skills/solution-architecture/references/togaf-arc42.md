# TOGAF ADM & arc42 Integration (Right-Sized for Iterative Delivery)

On-demand reference for `solution-architecture` and `blueprint-design-and-specification`. Maps industry-standard TOGAF ADM and arc42 frameworks cleanly onto ORION gates, **ORION Solution Blueprint (OSB)** (`orion/templates/solution-blueprint.md`), ADR governance, and specialist skills.

## 1. Right-Sized TOGAF ADM Mapping

Never run heavy enterprise bureaucracy on a small feature. Use the smallest slice matching task complexity:

| TOGAF ADM Phase | Core Question | ORION Artifact / Gate | When to include |
|---|---|---|---|
| **Preliminary** | Principles, governance, constraints, security baseline | `rules/AGENTS.md` + confirmed constraints (`D-000`) | Enterprise / multi-team |
| **A — Architecture Vision** | Stakeholders, goals, scope, success signal | UUC + Gate A + `business-analyst` Context Brief/RTM | Medium & enterprise |
| **B — Business Architecture** | Capabilities, value streams, processes | ArchiMate Business layer / OSB §6 | Enterprise |
| **C — Information Systems** | Data entities + Application containers/APIs | C4 L2, OSB §10 & §14, `de-pipeline-and-dq` contracts | Multi-service / data-AI |
| **D — Technology Architecture** | Cloud, compute, storage, IAM, network, AI/ML runtime | OSB §11–§13 + `platform-engineer` + `security-review` | Multi-service / prod |
| **E — Opportunities & Solutions** | Build vs buy, work packages, transition architectures | Trade-off matrix + specialist handoff packets | Multi-team / migration |
| **F — Migration Planning** | Sequencing, cutover, dual-run, rollback, risk/cost | Gate B plan + OSB §15–§17 | Migrations / prod change |
| **G — Implementation Governance** | Conformance checks during build | `quality-reviewer` + `architecture-quality-review` | Material changes |
| **H — Change Management** | Handling scope/constraint shifts | ORION Change Request (`orion/templates/change-request.md`) | Any material change |

## 2. Lean arc42 12-Section Map (Zero Duplication)

Include only sections relevant to the current scope; explicitly mark skipped sections `N/A — <reason>`.

| arc42 Section | Content | OSB / ORION Owner Link |
|---|---|---|
| **1. Introduction & Goals** | Requirements overview, top 3–5 quality goals, stakeholders | `D-000` + OSB §1–§4 (`business-analyst` RTM/BRD) |
| **2. Architecture Constraints** | Technical, organizational, regulatory, cost, timeline constraints | OSB §3 + verified facts vs `ASSUMPTION`/`UNKNOWN` |
| **3. Context & Scope** | Business & technical boundary | C4 L1 (`c4-structurizr-archimate.md`) + OSB §8 |
| **4. Solution Strategy** | Core technology choices & pattern rationale | OSB §7, §9 + `patterns-and-tradeoffs.md` + ADRs |
| **5. Building Block View** | Static decomposition (Level 1 -> Level 2/3) | OSB §8 (`c4_container`/`c4_component` JSON IR) |
| **6. Runtime View** | Key flows, latency budgets, failure/retry paths | `sequence` / `data_flow` / `rag_agent_flow` / `etl_flow` JSON IR |
| **7. Deployment View** | Environments, regions, IAM, network, CI/CD, observability | OSB §12 + `cloud-deploy-and-release` (`platform-engineer`) |
| **8. Cross-Cutting Concepts** | Auth/authz, logging, error handling, data privacy, AI guardrails, idempotency | OSB §13 + `security-review`, `ai-agent-and-mcp`, `de-pipeline-and-dq`, `ml-experiment-lifecycle` |
| **9. Architecture Decisions** | Index of all material decisions and status | OSB §18 -> **`orion/templates/adr.md`** (single ADR owner) |
| **10. Quality Requirements** | Measurable quality tree / NFR scenarios | OSB §5 + `patterns-and-tradeoffs.md` §3 |
| **11. Risks & Technical Debt** | Known risks, mitigations, owners, accepted debt | OSB §17 + severity `P0`–`P3` (`operating-principles.md`) |
| **12. Glossary** | Domain terms, acronyms, canonical metric/entity definitions | Shared vocabulary with `business-analyst` |

## 3. Pointer to Canonical ADR Governance

ADR creation, numbering, status lifecycle, superseding rules, and minimum review bar are owned by `skills/architecture-decision-records/SKILL.md` using **`orion/templates/adr.md`**. Do not duplicate ADR governance rules or create a competing template here.
