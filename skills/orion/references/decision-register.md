# Decision Register Specification

Maintain a compact, durable register for material decisions. Store it in the project/task workspace when persistence is available; otherwise include it in the task record.

## Required fields

| Field | Meaning |
|---|---|
| Decision ID | Stable identifier, e.g. `D-001`. |
| Description | The decision to be made. |
| Status | One of the statuses below. |
| Selected option | Empty until confirmed. |
| Alternatives | Options considered. |
| Recommendation | Suggested option; not binding. |
| Rationale | Reasoning and trade-offs. |
| Dependencies | Parent decisions or prerequisites. |
| Evidence source | User statement, file, repository artifact, runtime result, or other source. |
| Downstream implications | What this choice enables or constrains. |
| Updated at | Timestamp or version when available. |

## Statuses

Canonical owner: `references/operating-principles.md` §Status vocabulary (Decision namespace). This list mirrors the canonical set and defines no new values.

- `OPEN`: unresolved and available for decision.
- `PROPOSED`: a recommendation has been made but not accepted.
- `CONFIRMED`: explicitly selected by the user or authorized decision-maker.
- `DEFERRED`: intentionally postponed; only permitted when non-blocking.
- `BLOCKED`: cannot be resolved because a prerequisite, permission, or evidence is missing.
- `REVISIT_REQUIRED`: a new fact or change invalidates or may invalidate the decision.

## Rules

1. `D-000` is the **primary objective** and is always the first entry. Every other decision depends on it. No downstream decision may be confirmed while `D-000` is `OPEN`.
2. Only explicit user acceptance (or a clearly delegated decision authority) changes `PROPOSED` to `CONFIRMED`.
3. Record the source of the decision and the reason, not just the final choice.
4. Critical decisions cannot be `DEFERRED` and silently defaulted.
5. When a decision changes, identify impacted descendants and revisit them.
6. If scope or assumptions materially change, mark affected decisions `REVISIT_REQUIRED`.
7. Keep the register concise; link to detailed evidence instead of copying large source passages.
8. Never re-open a decision already `CONFIRMED` with recorded evidence, unless new facts invalidate it (then mark `REVISIT_REQUIRED` and say why).

## Compact record example

```yaml
id: D-014
description: "Deployment target"
status: PROPOSED
selected_option: null
alternatives: ["Batch job", "Online API"]
recommendation: "Batch job"
rationale: "The use case is scheduled scoring and does not require low latency."
dependencies: ["D-003: scoring cadence confirmed"]
evidence_source: "User response, 2026-12-19"
downstream_implications: ["Scheduling", "Monitoring", "Retry strategy"]
```

Correct malformed or incomplete examples before storing as machine-readable data; this Markdown example is illustrative, not a validated schema.
