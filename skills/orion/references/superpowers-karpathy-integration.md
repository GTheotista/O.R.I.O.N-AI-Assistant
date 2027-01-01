# Provenance & External Capability Integration (ORION v2.0)

ORION v2.0 consolidates overlapping workflow micro-skills into **14 lean process skills** and adds **8 domain & security playbooks** curated strictly for AI Engineering, Data Science, ML Engineering, Business Analysis, Data Engineering, and Software Engineering.

## Karpathy Guidelines mapped (upgraded)

| Principle | ORION v2.0 implementation |
|---|---|
| Think before coding | `karpathy-engineering-principles` (heuristics + "stop & ask if unclear"), Adaptive Grill, plan gate |
| Simplicity first | minimum sufficient implementation ("200 lines → 50", senior-engineer smell test) |
| Surgical changes | diff scope tied to accepted requirements; clean only own orphans |
| Goal-driven execution | concrete test transformations + `Step -> verify: [check]` mini-plan |

## Superpowers & v2.0 consolidation map

| Source capability | v1.0 skill(s) | ORION v2.0 skill |
|---|---|---|
| Brainstorming | `adaptive-brainstorming` | Merged into `references/adaptive-grill.md` |
| Writing + executing plans (+ GSD spec anchor) | `writing-plans`, `executing-plans` | `plan-and-execute` |
| Subagent-driven + parallel dispatch | `subagent-driven-development`, `parallel-agent-dispatch` | `agent-dispatch` |
| Requesting + receiving code review | `requesting-code-review`, `receiving-code-review` | `code-review-cycle` |
| Git lifecycle + worktrees + branch finish | `git-lifecycle`, `using-git-worktrees`, `finishing-development-branch` | `git-workflow` |
| Hybrid retrieval + token budget | `hybrid-context-retrieval`, `token-budget-management` | `context-and-token-budget` |
| TDD, debugging, verification, authoring, diagnostics | unchanged | `test-driven-development`, `systematic-debugging`, `verification-before-completion`, `writing-skills`, `agent-workflow-diagnostics` |

## Curated external inspirations (relevant to AI/DS/ML/BA/DE/SWE only)

| External source | Integrated into | Notes |
|---|---|---|
| Trail of Bits (`Differential Review`, `FP Check`, `Sharp Edges`, `Insecure Defaults`, `Supply Chain Risk`, `Variant Analysis`) | `security-review` | Static scanners (`CodeQL`/`Semgrep`/`pip-audit`) run only if verified installed |
| Anthropic `MCP Builder` | `ai-agent-and-mcp` | Tool schemas, transport, path/query validation, deterministic guardrails |
| Get Shit Done (`spec-first`) | `plan-and-execute` | Spec anchor rule preventing mid-execution drift (Scenario H) |

## Explicitly excluded (out of scope)

- `ffuf Web Fuzzing` — offensive web fuzzing/pentesting, outside daily AI/DS/BA scope.
- `Expo Skills` & `iOS Simulator` — mobile React Native / macOS Xcode development.
- `Webapp Testing / Playwright` — deferred as optional until browser E2E dashboard QA is needed (choose one, never duplicate).
