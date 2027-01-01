---
name: blueprint-design-and-specification
description: Use when transforming Business Analyst outputs (Context Brief, RTM, BRD, PRD, conflict registers) or structured requirements into an implementation-ready ORION Solution Blueprint (OSB) covering software, data, DS, ML, AI, cloud, BI, or integrated enterprise systems.
---

# Blueprint Design & Specification (ORION Solution Blueprint — OSB)

Owner agent: `solution-architect`. Prerequisite when source inputs are raw documents (PDF, DOCX, PPTX, XLSX, images/scanned docs, TOR, RFP, BRD, PRD): run `project-document-intelligence` / `ba-storytelling-and-specs` via `business-analyst` first.

## 1. End-to-End Traceability Chain

Every **ORION Solution Blueprint (OSB)** must connect five links without orphaned decisions or fabricated requirements:

`Business Requirements -> Technical Requirements -> Solution Design -> Implementation Plan -> Acceptance Criteria`

## 2. Canonical Template & Conditional Sections

Always author OSB using the single canonical template: **`skills/orion/templates/solution-blueprint.md`** (global: `~/.claude/skills/orion/templates/solution-blueprint.md`).

The template defines 20 numbered sections:
1. Executive Summary
2. Business Context and Objectives
3. Requirements Analysis
4. Functional Requirements
5. Non-Functional Requirements
6. Business Process Design
7. Solution Architecture
8. System Context and Component Architecture
9. Technology Stack Evaluation
10. Data Architecture
11. AI/ML Architecture *(conditional)*
12. Infrastructure and Deployment Architecture
13. Security Architecture
14. API and Integration Design
15. Implementation Roadmap
16. Resource and Cost Estimation
17. Risk Assessment
18. Architecture Decision Records
19. Requirements Traceability Matrix
20. Acceptance Criteria

**Right-sizing rule:** Not every project needs all 20 sections. Keep applicable sections concrete and mark omitted conditional sections `N/A — <brief reason>` rather than padding boilerplate or deleting numbering (so traceability links stay stable).

## 3. Domain Coverage Matrix

| Project Domain | Mandatory OSB Focus | Downstream Specialist Owner(s) |
|---|---|---|
| Software Engineering | §4–§5, §7–§9, §13–§15, §19–§20 | `software-engineer` |
| Data Engineering | §5, §8, §10 (grain, lineage, DQ, backfill), §12–§15 | `data-engineer` |
| Data Science | §3–§5, §10 (leakage, splits, metrics), §11, §19–§20 | `data-scientist` |
| Machine Learning | §5, §10–§13 (training, serving, drift, rollback), §16–§17 | `ml-engineer` |
| AI Engineering | §5, §8, §11 (RAG/agents/MCP/guardrails/evals), §13, §16 | `ai-engineer` |
| Cloud Infrastructure | §5, §8, §12–§13 (IAM, network, IaC, SLO, rollback), §16 | `platform-engineer` |
| Business Intelligence | §2–§6, §10 (KPI grain, SLA), §14–§15, §20 | `business-analyst` + `data-engineer` |
| Integrated Enterprise | Full §1–§20 as applicable + ArchiMate traceability | Coordinated specialists via ORION |

## 4. Evidence Honesty & Canonical Vocabulary

Follow `skills/orion/references/operating-principles.md` §Status vocabulary. OSB labels every material requirement, cost figure, capacity estimate, and architectural claim with:
- Canonical **Evidence** labels: `VERIFIED`, `USER_PROVIDED`, `INFERRED`, `ASSUMPTION`, `UNKNOWN`, `BLOCKED`
- OSB scoped **Evidence** extension (`extends canonical set with: REQUIRES CONFIRMATION`, Evidence namespace) for gaps needing stakeholder sign-off before design freeze
- Canonical **Decision** label `PROPOSED` for unapproved architectural choices/ADRs

Never fabricate requirements, quotes, pricing, SLA targets, latency benchmarks, or confirmed decisions. Document all assumptions explicitly and list open Business Analyst conflicts (`Open`) without silently picking a winner.

## 5. Procedure

1. **Validate inputs.** Verify source provenance (BA Context Brief, RTM, conflict register, or user-confirmed `D-000` requirements). If raw source documents are unread or need OCR, stop and route to `business-analyst`.
2. **Select applicable sections.** Map project domains to the 20 OSB sections and mark inapplicable sections `N/A — <reason>`.
3. **Populate §1–§6 (Business -> Technical bridge).** Preserve source requirement IDs (`FR-xxx`, `NFR-xxx`). Surface missing/conflicting requirements as `UNKNOWN` or `REQUIRES CONFIRMATION`.
4. **Populate §7–§14 (Solution Design).** Reuse `solution-architecture` rubrics, link `PROPOSED` ADRs (`architecture-decision-records`), and reference validated diagram JSON IR (`architecture-diagrams`) for C4/deployment/integration/data-flow/trust-boundary views.
5. **Populate §15–§17 (Execution, Cost & Risk).** Decompose phased workstreams, dependencies, milestones, deliverables, resource/cost ranges (never invent exact vendor quotes — mark `UNKNOWN` and escalate to `research-analyst`), and `P0`–`P3` risks.
6. **Populate §18–§20 (Governance & Verification).** Index ADRs, verify 100% traceability from Business Requirement -> Component -> Workstream -> Test/Acceptance Criterion in §19, and write measurable §20 Acceptance Criteria.
7. **Prepare specialist handoffs & review.** Emit canonical 10-field Task Packets (`orion/references/agent-delegation-contract.md`) for downstream specialists and send the OSB to `quality-reviewer` (`architecture-quality-review`).

## 6. Stop & Escalate

- Source documents missing, unreadable, or needing OCR -> route to `business-analyst`.
- Unresolved conflicts blocking architecture topology -> keep status `Open` and escalate to ORION.
- Host denial when writing OSB -> stop immediately and report `BLOCKED` (never wrap/retry).
- Never inline secrets, API keys, tokens, or `.env*` values in any OSB section.

## Anti-Patterns

- Padding inapplicable OSB sections with boilerplate instead of marking `N/A — <reason>`.
- Skipping `business-analyst` document extraction when raw PDF/DOCX/PPTX inputs are unread.
- Leaving `FR`/`NFR` IDs orphaned from architecture components, workstreams, or acceptance criteria.
- Presenting unconfirmed assumptions or open conflicts as finalized design decisions.

## Output Artifact

A completed **ORION Solution Blueprint (OSB)** based on `orion/templates/solution-blueprint.md`, preserving canonical Evidence labels, conditional section status, linked ADRs, diagram IR references, specialist handoff workstreams, and zero fabricated claims.
