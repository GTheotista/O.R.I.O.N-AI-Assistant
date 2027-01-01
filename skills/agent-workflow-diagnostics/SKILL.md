---
name: agent-workflow-diagnostics
description: Use when ORION or a subagent repeats work, ignores a plan, chooses poor skills, wastes tokens, fails to delegate appropriately, or produces low-quality output.
---

# Agent Workflow Diagnostics

Owner agent: `orion-orchestrator` (read-only evidence check; delegate code fixes to `software-engineer`).

Diagnose using observable evidence (transcripts, diffs, tool logs, exit codes) — never assumptions about hidden model state.

## 1. Diagnostic Procedure

1. Define the problem: session/task ID, expected behavior, actual behavior, and measurable impact (retries, token cost, latency, leaked tokens, missed gate).
2. Gather accessible transcripts, artifacts, tool logs, and skill/agent versions within permission boundaries.
3. Build a compact timeline with exact turn/tool/`path:line` evidence. Separate verified facts from hypotheses.
4. Classify the failure mode using the matrix below.
5. Propose the **smallest surgical fix** (rule, hook, trigger text, routing row, fixture, or task packet).
6. Re-test against the failure case **and** at least one non-applicable case.
7. **Session Retro → Automated Check** (Matt Pocock `retro` pattern): when a failure occurs ≥2×, promote the lesson from a prose reminder into a **deterministic check** (unit test, `orion-selfcheck.py` assertion, hook vector, or linter rule) so it cannot regress silently.

## 2. Known ORION Failure Patterns

| Symptom | Typical Root Cause | First Corrective Lever |
|---|---|---|
| Denied command retried via `cmd`/`sh`/`python` wrappers (`BEV-13`) | Missing fail-fast stop rule or hook | Enforce anti-wrapper rule in agent + `PreToolUse` hook |
| Same file read 3–4× (`CT-08`) | Path aliasing (`/tmp/...` vs Windows path) | Canonicalize paths once; maintain "files read" note |
| Mid-execution scope widened without stopping (`Scenario H`) | Weak spec anchor / treated user edit as approval | Mandate stop + `templates/change-request.md` |
| Stray CJK/foreign tokens in Indonesian output (`BEV-12`) | Output drift | Add language-hygiene check in eval runner / self-check |
| Subagent replies `BLOCKED` immediately | Missing canonical task-packet field | Populate all 10 fields before dispatching |
| Wrong skill loaded or unnecessary skill sprawl | Overlapping trigger descriptions | Tighten `Use when` / `Not for` in frontmatter & matrix |
| Graph/fixture mismatch (`BEV-14`) | Polluted test fixture pointing at wrong root | Verify `.graphify_root` & checksum before running eval |

## 3. Hard Limits

- If session logs or token telemetry are unavailable, state `UNKNOWN` and do not invent timings, token counts, or timelines.
- Never inspect credential files or `.env*` contents while diagnosing a session.

## Anti-Patterns

- Guessing hidden model state or inventing timings/token counts when logs are absent.
- Adding broad prose reminders instead of promoting recurring failures (≥2×) into deterministic checks.
- Reading `.env*` or credential files while inspecting failed session transcripts.
- Re-testing only the failing case without a non-applicable regression case.

## Output Artifact

```yaml
session_or_task: "<id>"
failure_mode: "BEV-13 | CT-08 | Scenario-H | BEV-12 | routing | fixture | other"
confidence: "VERIFIED | INFERRED | UNKNOWN"
evidence: ["turn/tool/path:line"]
smallest_fix: "<single surgical change>"
regression_check: "<fail case + 1 non-applicable case>"
residual_risk: "<unverified scope>"
```
