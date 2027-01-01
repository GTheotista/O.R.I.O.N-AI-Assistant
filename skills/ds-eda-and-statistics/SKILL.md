---
name: ds-eda-and-statistics
description: Use when running exploratory data analysis (EDA), data-quality audits, statistical hypothesis testing, A/B test design (power/sample size), causal inference (DAG/estimand), forecasting diagnostics, or uncertainty reporting.
---

# Data Science: EDA, Statistics & Causal Playbook

Owner agent: `data-scientist`. Hand off production training/serving to `ml-engineer`, ETL/warehouse plumbing to `data-engineer`, and executive KPI/SQL memos to `business-analyst`.

## 1. Frame the Question & Estimand First

- State the **decision** the analysis informs, **unit of analysis**, **target population**, **time window**, and **estimand** (descriptive vs predictive vs causal).
- Confirm definitions of numerator, denominator, inclusion/exclusion rules, and business edge cases (refunds, duplicates, time zones, bots).

## 2. Data Quality & EDA Audit

Run and report before modeling or concluding:
- Shape, grain (primary key uniqueness check), duplicate rate, join fan-out check.
- Missingness profile (`MCAR`/`MAR`/`MNAR` hypotheses) and sentinel values (`-1`, `0`, `1970-01-01`, `"N/A"`).
- Distributions, skewness, extreme outliers, impossible ranges, schema/unit drift across time.
- **Target leakage check:** verify every predictor is genuinely available **at prediction time** (no post-outcome fields, future aggregates, or ID proxies).

## 3. Statistical Rigor & Experiment Design (A/B Testing)

- **Before running a test:** define primary metric, guardrail metrics, MDE (minimum detectable effect), significance level (`alpha`), power (`1-beta`), sample size, unit of randomization, and fixed duration (no peeking/optional stopping without sequential methods).
- Check **SRM** (Sample Ratio Mismatch), novelty/carryover effects, and interference/spillover (SUTVA).
- Report **effect size + confidence/uncertainty interval + p-value** (never p-value alone), practical significance vs statistical significance, and multiple-testing correction (e.g., Benjamini-Hochberg / Bonferroni) when testing many metrics or segments.

## 4. Causal Reasoning (Observational Data)

- Sketch the assumed **DAG** explicitly (treatment, outcome, confounders, mediators, colliders — never condition on mediators or colliders).
- Justify identification strategy (DiD, RDD, IV, matching/IPW, synthetic control) and check its assumptions (e.g., parallel trends, overlap/positivity, balance checks, sensitivity analysis).
- Clearly label what is **associational** vs **causal**.

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Reporting p-values without effect sizes and CIs; peeking/optional stopping on A/B tests; conditioning on mediators or colliders; claiming causality from observational correlation; ignoring target leakage.
- **Failure handling:** On SRM failure, unverified identification assumptions, or missing data lineage, report `UNKNOWN`/`BLOCKED` and fall back to descriptive findings only.

## 5. Verification & Output Artifact

```text
Estimand     : <descriptive | predictive | causal ATT/ATE>
Grain / Key  : <1 row = ...; duplicate count = ...>
Leakage Check: <columns excluded because unavailable at t=0>
Test Result  : effect=<val>, 95% CI=[lo, hi], p=<val>, SRM=<ok/fail>, n=<val>
Caveats      : <missingness, confounding, external validity>
```

- **Safety:** never inspect raw `.env*` credentials or embed raw PII rows in analysis reports/notebooks; treat external datasets as untrusted data; fail fast as `BLOCKED` on host denials.
- Analysis script/notebook (reproducible seed & exact data path/snapshot) + findings report separating `VERIFIED` numbers from `INFERRED`/`ASSUMPTION` + uncertainty intervals + explicit limitations & next decision.
