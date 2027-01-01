---
name: architecture-decision-records
description: Use when creating, updating, superseding, indexing, or auditing Architecture Decision Records (ADRs) for material architectural, technology, data, AI/ML, infrastructure, or security choices.
---

# Architecture Decision Records (ADR) Governance

Owner agent: `solution-architect`. Reuses the **single canonical template** at **`skills/orion/templates/adr.md`** (global: `~/.claude/skills/orion/templates/adr.md`). **Never create a competing ADR template.**

Adapts ADR rigor from `Jeffallan/claude-skills` (`skills/architecture-designer`) and `alirezarezvani/claude-skills` (`engineering-team/skills/senior-architect`) to ORION's canonical Decision Register (`orion/templates/decision-register.md`) and Evidence labels (`orion/references/operating-principles.md`).

## 1. When to Write an ADR

Write an ADR when a decision is **costly to reverse**, **spans multiple components or teams**, or **locks a material trade-off**:
- Architectural style (modular monolith vs event-driven vs microservices).
- Primary storage, warehouse, vector store, or messaging/queue technology.
- API/protocol, authentication/authorization, encryption, or network trust-boundary design.
- AI/ML model/serving pattern, RAG retrieval strategy, or agent guardrail boundary.
- Cloud region, deployment platform, IaC approach, or CI/CD release strategy.
- Explicit build-vs-buy choices and accepted technical debt.

Skip ADRs for routine local code style, trivial bug fixes, or easily reversible internal helpers.

## 2. Canonical Template Mapping

Every ADR instantiated from `orion/templates/adr.md` must cover:
1. **Header metadata:** `ADR-NNN`, Status (`PROPOSED | ACCEPTED | SUPERSEDED | DEPRECATED`), Date (`YYYY-MM-DD`), Domain, Owner/Approver, and Related links (`D-xxx`, `decision-register.md`, OSB section, diagram IR, superseded ADR ID if any).
2. **Context & Problem Statement:** concrete problem, decision drivers (cost, latency, privacy, compliance, SLA, team fit), verified baseline facts (`path:line` / metrics), and explicit `UNKNOWN` markers.
3. **Options Considered (≥2 credible options):** always include Option A/baseline representing the simplest sufficient solution; document pros, cons/trade-offs, cost, operational complexity, and risk.
4. **Final Decision:** exact choice and explicit justification showing why it beats alternatives for the stated decision drivers.
5. **Consequences & Guardrails:** positive impacts, negative impacts / technical debt accepted, data/security/privacy impact, risks (`P0`–`P3`), and observability/verification checks.
6. **Rollback / Exit Criteria:** measurable trigger to revisit or reverse the decision and a safe rollback/migration path.

## 3. Lifecycle & Traceability Rules

1. **Sequential immutable IDs:** `ADR-001-<slug>.md`, `ADR-002-<slug>.md`, ... Never delete or reuse an ID once assigned.
2. **No self-approval:** `solution-architect` always creates new ADRs with status **`PROPOSED`**. Only explicit owner/approver confirmation transitions status to `ACCEPTED`.
3. **Superseding decisions:** when replacing an accepted decision, author a **new** ADR referencing `Supersedes: ADR-00X` in **Related**, and update the prior ADR's status to `SUPERSEDED` with `Superseded by: ADR-00Y` (preserving historical rationale).
4. **Deprecation:** if a decision is retired without replacement, set `DEPRECATED` and document the retirement date and reason.
5. **Traceability:** cross-link every ADR to:
   - Decision Register (`D-xxx`)
   - OSB §18 (when part of a blueprint)
   - Relevant requirements (`FR-xxx` / `NFR-xxx`) and diagram IR nodes
   - Downstream specialist Task Packets
6. **Evidence honesty:** never fabricate cost figures, latency benchmarks, or SLA guarantees to justify a preferred option. Mark missing facts `UNKNOWN` and escalate to `research-analyst` or the stakeholder.

## 4. Index Table Format (for OSB §18 or `docs/adr/README.md`)

```markdown
| ID | Title | Status | Domain | Drivers / Related | Supersedes / By | Approver |
|---|---|---|---|---|---|---|
| ADR-001 | <Title> | `PROPOSED` | Software | `D-001`, `NFR-001` | — | Pending |
```

## 5. Stop & Escalate

- Approver missing or stakeholders disagree on decision drivers -> keep status `PROPOSED` and escalate via ORION.
- New requirement overturns an `ACCEPTED` ADR during execution -> stop immediately, modify no files, emit a Change Request (`orion/templates/change-request.md`).
- Host denial when writing ADR files -> stop immediately and report `BLOCKED`.
- Never inline secrets, keys, tokens, or `.env*` values inside ADRs.

## Anti-Patterns

- Creating a second competing ADR template instead of reusing `skills/orion/templates/adr.md`.
- Self-marking a new ADR as `ACCEPTED` without explicit stakeholder approval.
- Deleting or overwriting an `ACCEPTED` ADR instead of superseding it with a new sequential ID.
- Fabricating vendor costs, benchmarks, or SLAs to justify a preferred option.

## Output Artifact

One or more sequential ADR Markdown files built from `orion/templates/adr.md`, plus an updated ADR index table linking decisions to `D-xxx`, requirements, risks, and rollback triggers.
