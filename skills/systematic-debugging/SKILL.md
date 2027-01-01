---
name: systematic-debugging
description: Use when a test, build, pipeline, query, model, or runtime behavior fails or produces unexpected results; identify root cause before changing code.
---

# Systematic Debugging

Owner agent: `software-engineer` (hand off data/ML anomalies to `data-scientist` / `ml-engineer`).

Establish root cause **before** proposing or applying a patch. Do not retry denied host commands or stack speculative workarounds.

## 1. Core Procedure

1. Reproduce the failure with the smallest reliable command, input, or fixture.
2. Read the complete error message, stack trace, exit code, and relevant recent diff (`git diff`).
3. Trace backwards from symptom to source — inspect actual inputs, types, schemas, versions, and environment state.
4. Formulate **one** falsifiable hypothesis explaining the observed failure.
5. Test that hypothesis with the smallest read-only check before editing code.
6. Apply a minimal root-cause fix (`test-driven-development`: failing regression test first).
7. Re-run the failing check **and** affected regression checks; report observed results.

## 2. Domain Quick Branches

- **SQL / Analytics mismatch:** check table grain, join fan-out (`COUNT(*)` before vs after join), `LEFT JOIN` filter placement (`ON` vs `WHERE`), `NULL` math, and timezone boundaries.
- **ML / Data Science (`NaN`, sudden score drop, too-good score):** check target leakage, train/test split overlap, scaler/imputer fit scope, class imbalance, and distribution shift.
- **LLM / RAG / Agent failure:** isolate retrieval (`recall@k`, wrong chunk, stale index) vs prompt/schema parsing vs tool contract error vs loop/timeout cap.

If three distinct fixes fail to resolve the issue, stop patching, summarize observed facts, and question the underlying architecture or assumptions with the user.

## Anti-Patterns

- Patching symptoms blindly without reproducing the failure and isolating root cause first.
- Stacking more than three speculative fixes without stopping to question assumptions.
- Dumping unredacted stack traces/logs containing secrets or PII.
- Retrying host-denied test or diagnostic commands through shell/interpreter wrappers.

## Output Artifact

```text
Root Cause : <path:line — observed mechanism, not symptom>
Evidence   : <repro command + exact error / exit code>
Fix & Test : <minimal patch + regression check result>
Residual   : <unverified paths or risks>
```

- **Not for:** speculative refactoring (`karpathy-engineering-principles`) or silent credential/log dumps — redact secrets/PII from stack traces and logs. Fail fast as `BLOCKED` on host denials (never wrap/retry).
