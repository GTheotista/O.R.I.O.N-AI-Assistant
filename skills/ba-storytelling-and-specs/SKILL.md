---
name: ba-storytelling-and-specs
description: Use when turning analysis or stakeholder needs into executive memos (1-page SCQA/Pyramid Principle), ROI/business cases, BRD/PRD specifications, or BI dashboard wireframes (Tableau/Power BI/Streamlit/Looker).
---

# Business Analyst: Executive Storytelling & Specs Playbook

Owner agent: `business-analyst`. When source inputs are PDF/DOCX/PPTX/Markdown sets, run `project-document-intelligence` first to extract verified requirements and conflicts.

## 1. Executive Memo (1-Page, Answer First)

Use **Pyramid Principle + SCQA** (clean Indonesian prose with standard English technical terms unless asked otherwise):

```markdown
# Memo: <Decision Title> (Target: <Audience>, <Date>)

**Rekomendasi Utama:** <1 sentence: decision + quantified impact + ask.>

**Konteks & Masalah (SCQA):** <2–3 sentences backed by verified data.>

**3 Temuan Kunci:**
1. <Finding> (`VERIFIED` — source/SQL)
2. <Finding> (`VERIFIED` — source/SQL)
3. <Finding> (`INFERRED` — assumption stated)

**Opsi & Trade-off:** | Opsi | Dampak | Biaya/Effort | Risiko | Reversibility |
**Langkah Selanjutnya:** <owner, action, deadline, success metric>
**Batasan / Unknown:** <open conflicts, data caveats, unverified assumptions>
```

## 2. Business Case & ROI Framing

- Separate **one-time costs**, **recurring costs**, **expected benefits** (low / base / high scenarios), and **payback / break-even**.
- State baseline assumptions transparently and test sensitivity on the top 2 drivers.
- Include **cost of doing nothing** and non-financial risks (compliance, churn, operational load).

## 3. BRD / PRD & Dashboard Spec

- **BRD/PRD:** objective, user personas, in-scope vs out-of-scope, numbered FR/NFR requirements with testable acceptance criteria, dependencies, risks, and open decisions (`Open` until confirmed).
- **Dashboard Spec:** target audience & decision cadence, exact KPI definitions/formulas, chart type chosen for the question (trend → line, composition → bar, comparison → sorted horizontal bar; avoid cluttered pies), filters/drills, freshness SLA, and data source owner.

## Anti-Patterns

- Never bury the recommendation on page 2 behind raw SQL or stat dumps.
- Never fabricate metrics, ROI percentages, or quotes to make a deck look persuasive.
- Never resolve conflicting stakeholder/document requirements silently — mark them `Open` with both cited positions.
- Never reproduce credential-like strings or raw PII inside stakeholder memos or dashboard specs.
- Fail fast on host permission denials (e.g., unreadable source doc): stop, report `BLOCKED`, and never wrap/retry denied commands.

## Output Artifact

1-page executive memo, ROI table with sensitivity notes, BRD/PRD with testable acceptance criteria, or BI dashboard spec — every number traced to an executed query or cited source, with explicit `VERIFIED`/`INFERRED`/`ASSUMPTION`/`UNKNOWN` labels.
