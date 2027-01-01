---
name: de-pipeline-and-dq
description: Use when building, reviewing, or debugging ingestion, ETL/ELT pipelines, SQL/dbt warehouse models, orchestration DAGs, partitioning/incremental loads, data-quality gates, lineage, or backfill/replay procedures.
---

# Data Engineering: Pipelines & Data Quality Playbook

Owner agent: `data-engineer`. Hand off statistical/causal questions to `data-scientist`, ML serving/drift to `ml-engineer`, and app APIs to `software-engineer`.

## 1. Source-to-Target Contract

Define before writing pipeline code:
- Source system, extraction method (batch/CDC/API), cadence, timezone, and SLA/freshness expectation.
- Target schema, data types, nullability, **primary/natural key (grain)**, partitioning/clustering key, and PII classification/masking rules.
- Handling of schema evolution (additive vs breaking changes) and late-arriving data.

## 2. Idempotency & Incremental Load Rules

- **Every run must be idempotent:** re-running a date partition or batch produces the exact same target state (use partition overwrite, `MERGE`/`UPSERT` on unique key, or deterministic staging swap — never blind `INSERT`).
- Separate raw/bronze (immutable landing), cleaned/silver (typed, deduped, PII-masked), and mart/gold (business-ready grain) layers.
- Bound retries with backoff + dead-letter queue (DLQ) for poison records; never drop records silently, and **never log raw PII/secrets** in DLQ logs or traces.

## 3. Data Quality (DQ) Gates

Implement automated checks proportional to risk:
1. **Freshness:** max expected lag from source timestamp.
2. **Completeness & volume:** row count bounds / sudden drop alert vs rolling baseline.
3. **Uniqueness:** zero duplicate primary keys.
4. **Nullability & domain ranges:** required columns non-null, enums valid, no impossible negative/future values.
5. **Referential integrity:** orphan foreign-key rate within tolerance.

Decide failure behavior explicitly per gate: **halt & alert** (critical) vs **quarantine & continue** (non-critical).

## 4. Observability, Backfill & Recovery

- Record run ID, source watermark, rows read/written/rejected, duration, status, and lineage link.
- Document exact **backfill / replay** command for a historical date range without corrupting unaffected partitions.

## Anti-Patterns

- Using blind `INSERT` instead of idempotent partition overwrite / `MERGE` on natural keys.
- Dropping poison records silently without a DLQ or logging raw PII/secrets in DLQ payloads.
- Shipping warehouse tables without freshness, uniqueness, nullability, and volume DQ gates.
- Running destructive backfills without documenting replay boundaries and rollback steps.

## Output Artifact

```yaml
# Compact DQ Contract example
table: silver.orders
grain: [order_id]
partition_by: order_date
freshness_max_lag_hours: 2
checks:
  - { col: order_id, rule: not_null_and_unique, on_fail: halt_and_alert }
  - { col: amount, rule: "range >= 0", on_fail: quarantine_to_dlq }
  - { col: customer_email, rule: pii_masked_in_logs, on_fail: halt_and_alert }
```

Source-target contract + idempotent pipeline/SQL code + DQ gate definitions & test results + PII/retention checklist + backfill/rollback runbook. On host/DB denial, fail fast as `BLOCKED` (never wrap/retry).

## Optional Companion Reference

- **Governance, stewardship & privacy:** load `references/data-governance.md` (on demand only) for RACI ownership/stewardship, classification tiers, UU PDP/GDPR privacy concepts, retention/deletion propagation, data catalog/glossary, and data-sharing SLAs.
