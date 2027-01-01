---
name: technical-feasibility-and-poc
description: Use when validating high-risk technical assumptions through time-boxed spikes or proof-of-concept (PoC) experiments before locking an OSB or ADR, including retrieval/RAG quality, latency, inference cost, throughput, library compatibility, quota limits, and GO/REVISE/NO-GO feasibility verdicts.
---

# Technical Feasibility & PoC Playbook

Owner agent: `solution-architect` (delegates execution spikes to `ai-engineer`, `ml-engineer`, `data-engineer`, `software-engineer`, or `platform-engineer`; external pricing/license/quota lookup to `research-analyst`; independent check to `quality-reviewer`).

**Scope boundary:** `solution-architecture` evaluates options conceptually (weighted matrix). This skill runs **bounded, empirical spikes/PoCs** to replace high-risk `ASSUMPTION`/`UNKNOWN` items with measured evidence *before* committing to full implementation or marking an ADR `ACCEPTED`.

## 1. When to Require a PoC (Risk Gate)

Trigger a spike/PoC only when an assumption could flip topology, violate a `Must` NFR, or cause major rework:
- **AI/RAG:** retrieval recall, groundedness/hallucination rate, p95 latency, or cost per validated answer.
- **Data/ML:** schema feasibility, actual data quality/volume, leakage-free baseline viability, or inference memory/latency.
- **Platform/Integration:** undocumented API behavior, vendor rate/quota limits, cold-start latency, VPC/auth constraint, or licensing fit.

Skip PoCs for well-proven standard CRUD/plumbing where existing repo code already demonstrates feasibility.

## 2. Time-Boxed Spike Procedure

1. **State the hypothesis & decision link.** Name the exact `FR/NFR`, `OSB §`, or `PROPOSED` `ADR-xxx` that depends on the result.
2. **Pre-register measurable Go / Revise / No-Go thresholds** *before* running the experiment (prevent moving goalposts after seeing a demo).
3. **Define strict box & isolation.**
   - Hard **time-box** (e.g., 1–2 days or bounded iteration cap), cost ceiling, and sample dataset (synthetic or approved non-PII subset).
   - Isolate code in a clearly marked spike branch/scratch folder — **never merge throwaway PoC code straight into production** without refactoring/TDD/review.
4. **Measure against baseline & worst-case shapes.** Include representative hard cases (long documents, skewed distributions, concurrent requests, malformed input, missing data) — not just one happy-path demo!
5. **Compute unit economics & operational constraints.** Extrapolate cost, latency, memory, and quota from measured samples to expected 12-month load (label extrapolations `INFERRED`, measured values `VERIFIED`, vendor pricing `UNKNOWN` unless sourced with date).
6. **Issue verdict & feed back to ADR/OSB:**
   - **`GO`** — meets all `Must` criteria with acceptable margin; attach evidence to ADR/OSB.
   - **`REVISE`** — viable with concrete architecture/parameter change or narrower scope; update OSB/options and re-check if material.
   - **`NO-GO`** — fails kill criteria; document why, reject option in ADR, escalate alternative to ORION.

## 3. PoC Charter & Verdict Template

```markdown
- **PoC ID / Linked ADR or OSB:** `POC-001` -> `ADR-003`, `NFR-002`
- **Hypothesis:** `<specific falsifiable technical claim>`
- **Time-Box / Cost Cap / Data:** `<box, cap, synthetic/approved subset>`
- **Pre-Registered Criteria:** Go=`<metric >= X>` | Revise=`<range>` | No-Go=`<metric < Y>`
- **Observed Results (`VERIFIED`):** baseline vs candidate across happy + hard cases
- **Extrapolated Load/Cost (`INFERRED`):** assumptions stated explicitly
- **Verdict:** `GO | REVISE | NO-GO` + limitations & cleanup status
```

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Cherry-picking a single happy-path demo as proof of production readiness; moving success thresholds after failing; promoting hacky spike code directly to production; fabricating benchmark/pricing numbers; leaving live cloud PoC resources/costs running after verdict.
- **Safety & failure handling:** Never install packages, incur cloud spend, touch production data, or read `.env*`/secrets without Explicit Execution Approval. If runtime/API/quota blocks the spike, report `BLOCKED` or `UNKNOWN` — never extrapolate from zero measurements or retry host denials via wrappers.

## Output Artifact

**PoC Charter + Measured Evidence Report + `GO / REVISE / NO-GO` Verdict** (plus cleanup confirmation and ADR/OSB evidence updates).
