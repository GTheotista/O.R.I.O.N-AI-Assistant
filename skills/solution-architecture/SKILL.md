---
name: solution-architecture
description: Use when running architecture discovery, requirements decomposition, NFR/scalability modeling, architectural pattern selection, weighted technology evaluation, integration and security boundary design, cloud architecture blueprints, enterprise modeling (C4/Structurizr, ArchiMate, TOGAF ADM, arc42), or architecture documentation.
---

# Solution Architecture Playbook

Owner agent: `solution-architect`. Hand off document extraction/OCR and BRD/PRD/RTM to `business-analyst`, application code/APIs to `software-engineer`, ETL/ELT/lineage to `data-engineer`, statistical/causal modeling to `data-scientist`, ML training/serving to `ml-engineer`, LLM/RAG/agent/MCP internals to `ai-engineer`, cloud deploy/CI-CD/IaC execution to `platform-engineer`, external vendor research to `research-analyst`, formal diff/security audits to `security-review`, and independent acceptance review to `quality-reviewer`.

Adapts architectural concepts from the two approved external references (conceptual adaptation only; zero runtime dependencies):
- **`alirezarezvani/claude-skills`** (`engineering-team/skills/senior-architect`): constraints-first discovery, boundary/trust-boundary mapping, separation of architecture from engineering implementation, dependency/coupling risk analysis, and cross-domain specialist alignment.
- **`Jeffallan/claude-skills`** (`skills/architecture-designer`): requirements-driven architecture, style and storage selection, NFR and scalability checklists, explicit trade-off analysis, ADR rigor, and design review readiness.

## 1. Scope Boundary (Single Owner per Concern)

| Concern | Single Owner (do not overlap) |
|---|---|
| Requirements decomposition, system design, patterns, NFRs, tech evaluation, integration/security boundaries | **`solution-architecture`** (this skill) |
| End-to-end **ORION Solution Blueprint (OSB)** packaging | `blueprint-design-and-specification` (`orion/templates/solution-blueprint.md`) |
| ADR lifecycle & governance | `architecture-decision-records` (`orion/templates/adr.md` — single template) |
| Independent 13-dimension architecture quality review | `architecture-quality-review` (`quality-reviewer`) |
| Interactive HTML/SVG rendering from typed JSON IR | `architecture-diagrams` (`scripts/render_diagram.py`) |
| Existing repository dependency-graph lifecycle (`graphify-out/`) | `graphify-project-mapping` |
| Threat/diff/dependency security review & FP check | `security-review` |
| Raw document extraction/OCR, Context Brief, RTM, BRD/PRD | `project-document-intelligence` / `ba-storytelling-and-specs` (`business-analyst`) |

## 2. On-Demand Reference Loading

Load **only** the reference needed for the current task (never load all three by default):
- `references/patterns-and-tradeoffs.md` — architectural styles, database/storage rubric, NFR & scalability checklist, weighted technology evaluation matrix, coupling and cloud readiness checks.
- `references/c4-structurizr-archimate.md` — C4 L1–L4 zoom guidance, minimal Structurizr DSL template, ArchiMate 3-layer traceability, mapping to `architecture-diagrams` typed JSON IR.
- `references/togaf-arc42.md` — right-sized TOGAF ADM phases (A–H) and lean arc42 12-section map linked to `orion/templates/adr.md` and specialist skills.

## 3. Procedure

1. **Confirm task & gate.** Verify UUC confirmation (and `D-000` objective + Gate A for complex designs). Never bypass ORION approval gates.
2. **Validate requirements & grounded baseline.**
   - Separate verified facts (`path:line`, measured metrics, approved BA Brief/RTM/BRD/PRD) from `USER_PROVIDED`, `INFERRED`, `ASSUMPTION`, `UNKNOWN`, `BLOCKED`, and `REQUIRES CONFIRMATION`.
   - Flag missing requirements, conflicting thresholds, implicit constraints, and technical dependencies — never fill gaps with fabricated assumptions.
   - For existing repositories, route dependency/impact discovery to `graphify-project-mapping` (read-only state check first).
   - Capture measurable NFRs (load/growth, p50/p95/p99 latency, availability SLO, RPO/RTO, cost ceiling, data classification/residency, compliance, team capacity) before locking topology.
3. **Define system context & architectural boundaries.**
   - Map actors, external systems, deployable containers, component responsibilities, data ownership, API/interface contracts, and trust boundaries.
   - Select the right-sized view: concise design note + C4 L1/L2 for single-team systems; C4 L2/L3 + lean arc42 + OSB for multi-domain platforms; add ArchiMate + right-sized TOGAF ADM only for enterprise/multi-team transformations.
4. **Select patterns & evaluate technology options.** Load `references/patterns-and-tradeoffs.md`. Compare ≥2 credible options (always including the simplest sufficient baseline such as modular monolith or managed service before distributed complexity). Score against weighted NFR criteria; escalate unverified external vendor pricing/quotas to `research-analyst`.
5. **Embed security, data, AI/ML & operability.**
   - Explicit trust boundaries, authn/authz placement, least-privilege IAM, encryption in transit/at rest, secret-manager references (never inline secrets), egress limits.
   - Align data contracts & DQ (`de-pipeline-and-dq`), LLM/RAG/MCP guardrails (`ai-agent-and-mcp`, `ai-rag-and-eval`), ML reproducibility/drift/rollback (`ml-experiment-lifecycle`), and deployment/observability/rollback (`cloud-deploy-and-release`).
6. **Produce decisions, blueprints & diagrams without duplication.**
   - Author material choices via `architecture-decision-records` (`orion/templates/adr.md`, status `PROPOSED`).
   - Package complex multi-domain designs via `blueprint-design-and-specification` (`orion/templates/solution-blueprint.md`).
   - Emit validated typed JSON IR to `architecture-diagrams` for `c4_context`, `c4_container`, `c4_component`, `deployment`, `integration`, `data_flow`, `trust_boundary`, or existing types (label unbuilt nodes `NOT PROVISIONED`).
7. **Prepare specialist handoffs & independent review.** Decompose implementation into bounded workstreams with canonical 10-field Task Packets (`orion/references/agent-delegation-contract.md`), then route to `quality-reviewer` with `architecture-quality-review` (and `security-review` on trust boundaries).

## 4. Stop & Escalate

- Missing NFRs that materially flip topology (e.g., 10 RPS vs 10,000 RPS, strict residency, RPO = 0) → mark `UNKNOWN` / `REQUIRES CONFIRMATION` and escalate to ORION.
- Raw documents still needing extraction/OCR → route to `business-analyst` (`project-document-intelligence`).
- Conflicting constraints or mid-execution architecture change → stop, modify no files, emit a Change Request via ORION (`orion/templates/change-request.md`).
- Host permission denial → stop immediately and report `BLOCKED` (never wrap/retry).

## 5. Anti-Patterns

- Proposing microservices, Kafka, Kubernetes, or multi-region active-active without verified NFRs requiring them.
- Fabricating traffic numbers, cloud costs, latencies, or unstated business requirements.
- Creating a competing ADR template or second HTML/SVG diagram renderer.
- Depicting `NOT PROVISIONED` components as live production infrastructure.
- Self-approving ADRs or skipping independent `quality-reviewer` evaluation.
- Inlining secrets, tokens, or `.env*` contents inside docs, DSL, or diagram metadata.

## Output Artifact

- Grounded discovery & requirements validation summary (with canonical Evidence labels).
- System context, component boundaries, data flows, API contracts, and trust boundaries.
- Weighted technology evaluation matrix + simplest-sufficient baseline comparison.
- Links to `PROPOSED` ADRs (`orion/templates/adr.md`), OSB (`orion/templates/solution-blueprint.md`), validated diagram JSON IR, and specialist handoff contracts.
