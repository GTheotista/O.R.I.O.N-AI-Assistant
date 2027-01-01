# Knowledge and Token Observability

## Purpose

Make the Hybrid Knowledge Engine measurable. Token reduction alone is not success if it increases errors or stale-context risk.

## Operational metrics

| Metric | Definition / use |
|---|---|
| Input tokens per task | Prompt/context tokens consumed, segmented by instruction, memory, retrieval, and tool output where available. |
| Output tokens per task | Generated tokens; distinguish user-facing output from internal/tool output when possible. |
| Cost per validated task | Total model/tool cost divided by tasks meeting acceptance criteria. |
| Context reuse rate | Share of relevant context satisfied by fresh cached summaries/indexes rather than repeated broad reads. |
| Cache hit rate | Reusable cache retrievals divided by cache lookups; pair with freshness checks. |
| Retrieval precision@k | Share of top-k retrieved items judged relevant. |
| Retrieval recall@k | Share of known relevant items recovered in a test set, where ground truth exists. |
| Source freshness | Proportion of retrieved derived records matching current source version/hash. |
| Provenance coverage | Share of material claims/context entries with traceable source references. |
| Index coverage | Authorized supported sources indexed / authorized supported sources discovered. Report exclusions and parser gaps. |
| Context expansion rate | Frequency of escalation from summary to source-level/broad retrieval. |
| Correction/rework rate | Tasks requiring correction due to missing, stale, or misinterpreted context. |

## Quality guardrails

- Measure on representative tasks, not only synthetic examples.
- Evaluate retrieval relevance with human judgments or labeled queries where feasible.
- Track stale retrieval and permission leakage as high-severity incidents.
- Monitor task correctness, acceptance rate, and rework alongside token cost.
- Compare against a baseline workflow using equivalent tasks and quality criteria.

## Suggested acceptance criteria for an initial pilot

Define thresholds after establishing a baseline. Do not invent universal numeric targets. A pilot should demonstrate:

1. Reduced redundant context loading on repeat tasks.
2. No material regression in correctness or acceptance rate.
3. Traceable sources for material technical claims.
4. No cross-project or permission-boundary leakage.
5. Reliable invalidation when source files change.
6. Measurable cost/latency improvements on a representative workload.

## Reporting

Report the measurement window, sample size/task mix, baseline, instrumentation limitations, confidence/uncertainty, failures, and trade-offs. Avoid cherry-picking only the most favorable tasks.
