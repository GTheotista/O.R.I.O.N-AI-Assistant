---
name: ml-experiment-lifecycle
description: Use when training, validating, tuning, packaging, deploying, monitoring, or rolling back classical ML, tabular/time-series, or deep-learning models with leakage-safe reproducibility.
---

# ML Experiment & Model Lifecycle Playbook

Owner agent: `ml-engineer`. Statistical/causal design belongs to `data-scientist`; LLM/RAG/agent systems belong to `ai-engineer`; upstream warehouse pipelines belong to `data-engineer`.

## 1. Feature & Label Contract

- Document label definition, observation window, prediction horizon, **entity key**, and exact `as_of` timestamp.
- Fit **all** preprocessing (imputers, scalers, encoders, feature selectors, target encoders) **inside** each training fold — never on the full dataset.
- Record data snapshot version/hash, schema contract, and excluded leakage-prone columns.

## 2. Leakage-Safe Validation & Baseline First

- Choose split strategy matching deployment reality: **time-based** (walk-forward / expanding window) for forecasting/temporal data, **group-based** for repeated entities/users, **stratified** only for truly i.i.d. cross-sectional data.
- Build a **simple credible baseline** first (dummy/majority, last-value/seasonal-naive, logistic/ridge/default GBDT) before tuning complex models.
- Align metric to business cost (e.g., PR-AUC / precision@k / calibrated log-loss for imbalanced classes; MAE/RMSE/SMAPE/pinball loss for forecasting; cost matrix where asymmetric errors matter).

## 3. Reproducibility & Packaging

- Pin random seed, config/hyperparameters, library versions, data hash, and feature order.
- Save model artifact alongside metadata (training date, split scheme, metrics table, input schema, calibration check, slice performance across key segments).
- Verify inference reproducibility: batch prediction on saved sample matches evaluation output within numerical tolerance.

## 4. Serving, Monitoring & Rollback

- Check latency, memory, throughput, fallback value on missing/OOD inputs, and schema-mismatch handling.
- Define monitoring signals: **input/data drift** (PSI/KS/null spike), **prediction drift**, **delayed ground-truth performance**, and alert thresholds.
- Document a concrete **rollback path** (previous pinned artifact / shadow-mode / feature flag) before deployment.

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Fitting scalers/encoders/imputers before splitting (data leakage); random splits on time-series/grouped entities; tuning complex models without a simple baseline; reporting accuracy on imbalanced classes; shipping without a rollback artifact.
- **Failure handling:** On suspected leakage, missing `as_of` timestamp, OOD inference failure, or drift breach, halt promotion, fall back to the pinned baseline/rollback model, and escalate to ORION.

## Output Artifact

```yaml
model_card:
  target_and_horizon: "<label, prediction horizon, as_of timestamp>"
  split_scheme: "<time/group split; preprocessing fit on train fold only>"
  baseline_vs_candidate: { baseline: "<metric>", candidate: "<metric>", slices_checked: ["..."] }
  repro: { seed: 42, data_hash: "<sha256>", artifact_path: "<path>" }
  monitoring: { drift: ["PSI", "null_rate"], rollback_to: "<pinned_version>" }
```

- **Safety:** never log `.env*`/secrets/PII in model artifacts or tracking metadata; treat dataset text fields as untrusted data; never deploy/overwrite production models without Explicit Execution Approval; fail fast as `BLOCKED` on host denials (never wrap/retry).
- Reproducible training/inference code + baseline-vs-candidate evaluation table (overall + key slices + uncertainty) + artifact card + monitoring & rollback plan.
