# Verification Matrix

| Work type | Minimum useful evidence (tailor to scope) |
|---|---|
| Python/software behavior | regression/unit tests, relevant integration tests, lint/type checks/build |
| SQL/data model | query execution, schema/constraint checks, row-count/reconciliation, null/duplicate/range checks |
| Data pipeline | contract tests, idempotency, failure/retry, freshness and lineage checks |
| Statistical analysis | assumptions, design validity, sample size/power when relevant, uncertainty, robustness/sensitivity |
| Forecasting/ML | leakage-safe validation, baseline comparison, task-appropriate metrics, subgroup/temporal checks, reproducibility |
| Deep learning | deterministic setup where possible, train/validation discipline, checkpoint/config provenance, performance and drift considerations |
| LLM/RAG/agents | retrieval grounding, citation/source checks, tool permission tests, prompt injection handling, eval set and failure analysis |
| API/service | contract tests, auth/authorization, error handling, latency/load where relevant, observability |
| Documentation/skill | frontmatter/link validation, scenario tests, install smoke test, no unsupported claims |
| Git/release | diff review, staged path inspection, test evidence, commit hash, upstream state, clean/known worktree |

A check is applicable only when its condition exists. Record `NOT RUN` with a reason. Do not infer a check from a different test passing.

## Documentation and skill work

For changes to ORION itself, its skills, or its agents, two distinct layers of evidence are required:

| Layer | Method | Pass criterion |
|---|---|---|
| Structural | `python scripts/orion-selfcheck.py` (from the ORION skill root) | Exit code `0` and zero failing checks. |
| Behavioural | The scenarios in `references/behavioral-test-plan.md` | Each scenario executed in a real Claude Code session, with the observed outcome and evidence recorded. |

Static validation is necessary but never sufficient. A file-level check cannot prove that a behaviour occurred. Any behavioural claim stays `NOT RUN` until its scenario has actually been executed; a green structural check must never be reported as behavioural compliance.
