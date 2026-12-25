# Validation and Delivery Protocol

## Validation dimensions

Select applicable checks based on task type and risk.

### Data and analytics

- Schema, type, range, uniqueness, null, referential-integrity, freshness, and distribution checks.
- Row-count and reconciliation checks.
- Metric definitions, denominator logic, cohort windows, and aggregation correctness.
- Sampling bias, selection bias, missingness, outliers, and uncertainty.

### Statistics and experiments

- Assumptions and diagnostics appropriate to the method.
- Effect size and uncertainty intervals, not p-values alone.
- Power/sample size and multiple testing where relevant.
- Sensitivity/robustness checks and causal identification assumptions.

### Machine learning

- Leakage-safe split strategy and temporal/group structure where relevant.
- Baselines and task-appropriate metrics.
- Preprocessing fit only on training folds/data.
- Calibration, threshold selection, subgroup/error analysis, and uncertainty where relevant.
- Reproducibility, model artifact version, and inference contract.

### Software and pipelines

- Unit, integration, contract, regression, and edge-case tests.
- Error handling, retries, idempotency, resource limits, and observability.
- Security and dependency checks where applicable.
- Performance/load tests where required.

### LLM/RAG/agents

- Retrieval precision/recall or judged relevance.
- Groundedness, citation correctness, refusal/permission behavior, and prompt-injection resilience.
- Tool-call correctness, state transitions, and approval-gate enforcement.
- Latency, token usage, cost, and failure recovery.

## Evidence format

For each check, record:

- Check name and purpose.
- Command/tool or method actually used.
- Input/version/environment.
- Expected criterion.
- Observed result.
- Pass/fail/not-run status.
- Evidence location or source reference.

Do not invent output. If a check was not run, mark it `NOT RUN` and explain why.

## Failed validation

1. Diagnose the failure and its scope.
2. Determine whether correction is inside approved scope.
3. If material, pause and seek approval.
4. Correct, rerun relevant checks, and preserve the failure history.
5. If unresolved, deliver a clear limitation and blocker rather than overstating success.

## Delivery

Use `templates/delivery-report.md`. Include the requested artifacts, usage instructions, decisions, actual validation results, known limitations, security/privacy notes, reproduction instructions, deployment/rollback details when applicable, and recommended next step.
