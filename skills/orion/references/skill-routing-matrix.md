# Skill Routing Matrix (ORION v3.0 — "Solution Architecture & Blueprint")

Use this matrix to select the **smallest sufficient workflow**: 14 lean process skills + 23 deep domain/security/operations playbooks (37 non-ORION skills total). A skill's presence does not mean it must be loaded on every request.

All paths in this file are relative to the ORION skill root (`~/.claude/skills/orion/` for a global install).

| Situation | Primary skill | Owner agent / add only when useful |
|---|---|---|
| `/orion` invoked with no arguments | `orion` → Command Center menu (`../SKILL.md`) | none yet — load after selection |
| Objective not yet established / ambiguous feature or design | `orion` → `references/adaptive-grill.md` (objective-first rule + option exploration) | `plan-and-execute` after Gate A |
| Any code write, review, or refactor | `karpathy-engineering-principles` | `test-driven-development` for behavior changes |
| Approved multi-step plan (write + inline execute + spec anchor) | `plan-and-execute` | `agent-dispatch` if isolated/parallel |
| Delegate bounded tasks (sequential or parallel independent streams) | `agent-dispatch` | specialist agent(s) |
| Behavior change or bug fix | `test-driven-development` | `systematic-debugging` on failure |
| Test / build / pipeline / runtime failure | `systematic-debugging` | `test-driven-development` |
| Request review or process review feedback | `code-review-cycle` | `quality-reviewer` + `security-review` |
| Security diff review, FP check, sharp edges, insecure defaults, deps audit | `security-review` | `quality-reviewer` (read-only) |
| Before completion claims or commit | `verification-before-completion` | repo checks / tests |
| Git preflight, sync, worktrees, scoped commit, push, branch finish | `git-workflow` | `git-release-manager` |
| Repository architecture, dependency, symbol, or impact analysis | `graphify-project-mapping` — owns Graphify lifecycle | `context-and-token-budget` |
| Context-heavy repo / KB / repeated reads / token pressure | `context-and-token-budget` | `graphify-project-mapping` |
| Read project documents (PDF/DOCX/PPTX/MD) → Context Brief & RTM | `project-document-intelligence` | `business-analyst` |
| End-to-end solution architecture, NFRs, patterns, tech evaluation, C4/ArchiMate/TOGAF/arc42 | `solution-architecture` | `solution-architect` |
| Turn BA outputs / structured requirements into **ORION Solution Blueprint (OSB)** | `blueprint-design-and-specification` | `solution-architect` (after `business-analyst` if raw docs) |
| Create, supersede, index, or audit Architecture Decision Records (`templates/adr.md`) | `architecture-decision-records` | `solution-architect` |
| Independent 13-dimension architecture/OSB/ADR quality review (`P0`–`P3`) | `architecture-quality-review` | `quality-reviewer` + `security-review` |
| Time-boxed spike / PoC to validate high-risk technical assumptions (`GO/REVISE/NO-GO`) | `technical-feasibility-and-poc` | `solution-architect` (+ domain specialist for spike) |
| End-to-end 5-link bi-directional traceability, orphan checks, change impact & validation closure | `requirements-traceability-and-validation` | `qa-architect` (+ `business-analyst` / `solution-architect`) |
| System-level test strategy, test pyramid/matrix, CI gates, fixtures & concise load testing | `test-strategy-and-automation` | `qa-architect` |
| Pre-implementation threat modeling (STRIDE/attack trees), trust boundaries & OSB §13 | `threat-modeling-and-security-architecture` | `security-architect` (+ `quality-reviewer` later) |
| Service/API contracts (OpenAPI/AsyncAPI/JSON Schema), versioning, RFC 9457, contract tests | `api-and-contract-governance` | `software-engineer` (+ `qa-architect` / `solution-architect`) |
| Platform-agnostic SLI/SLO/error budgets, burn-rate alerts, RED/USE, incidents, DR drills | `sre-and-reliability-engineering` | `platform-engineer` |
| LLM prompts, RAG chunking/retrieval, groundedness, evals, cost/latency | `ai-rag-and-eval` | `ai-engineer` |
| Reduce LLM provider API **request count** / cost (caching, routing, batch, budgets) | `llm-request-efficiency` | `ai-engineer` (+ `software-engineer` for code) |
| Claude/Anthropic API errors from Claude Code (HTTP 400 A–F, UNKNOWN, non-400 routing) | `claude-api-error-triage` | `ai-engineer` (+ `software-engineer` for classifier) |
| Containerize, build, push, deploy, shift traffic, or roll back on Google Cloud Run | `cloud-deploy-and-release` | `platform-engineer` |
| Turn analysis, exec memo, or dataset into decision-ready `.pptx` deck + ledger | `presentation-drafting` | `business-analyst` |
| Interactive system, C4, deployment, integration, data flow, trust boundary, ETL/ELT, RAG/agent, ERD, sequence, or state diagram (JSON IR → HTML/SVG) | `architecture-diagrams` | `platform-engineer` (compiler) / `solution-architect` (IR spec) / `data-engineer` / `ai-engineer` |
| AI agents, tool schemas, LangGraph, **Google ADK**, deterministic guardrails, MCP servers | `ai-agent-and-mcp` *(+ `ai-agent-and-mcp/references/google-adk.md`)* | `ai-engineer` + `security-review` |
| EDA, data audit, leakage check, hypothesis/A-B test, causal DAG/estimand | `ds-eda-and-statistics` | `data-scientist` |
| Train, validate, tune, package, serve, monitor drift, rollback ML/DL | `ml-experiment-lifecycle` | `ml-engineer` |
| KPI tree, cohort/funnel/retention/RFM SQL, variance decomposition | `ba-kpi-and-sql-analytics` | `business-analyst` |
| 1-page exec memo (SCQA/Pyramid), ROI/business case, BRD/PRD, BI dashboard spec | `ba-storytelling-and-specs` | `business-analyst` |
| ETL/ELT, SQL warehouse models, idempotency, DQ gates, lineage, backfill *(+ data governance/privacy ref)* | `de-pipeline-and-dq` *(+ `de-pipeline-and-dq/references/data-governance.md`)* | `data-engineer` |
| Claude Code login / SSO / MFA blocker | `claude-code-auth` | none |
| Create, revise, test, or package a skill | `writing-skills` | `agent-workflow-diagnostics` |
| Repeated errors, drift, poor routing, or excessive cost/tokens | `agent-workflow-diagnostics` | `context-and-token-budget` |

## Selection rules

1. Prefer one primary skill. Add a second only when it handles a distinct phase or risk.
2. Do not load a whole reference directory by default; open only the files referenced by the selected skill.
3. For simple tasks, skip process skills unless explicitly requested or a concrete risk makes them necessary. **Skipping a process skill never skips the Universal Understanding Checkpoint** — the UUC restate-and-confirm applies to every request, including trivial ones (`../SKILL.md`, "Universal Understanding Checkpoint").
4. Do not run parallel writers against shared files, branches, databases, or mutable state.
5. When context is constrained, delegate bounded exploration and request findings with paths, line ranges, evidence and a concise summary.
6. Always preserve mandatory approval, permission, source-of-truth and verification rules from the master skill.
7. If the objective is not yet established, `adaptive-grill` precedes every other skill. Do not route to implementation skills before the objective is confirmed.
8. When the Command Center menu is displayed, load nothing but the selected category's template file. Opening the other three command-center template files, or specialist skills and agents, before the user has chosen is a token-efficiency failure. The four command-center template files are `references/command-center/01`–`04` — three category templates plus the `Other` intake guide; the `templates/` directory holds ten separate delivery artifacts and is unrelated to the menu.
