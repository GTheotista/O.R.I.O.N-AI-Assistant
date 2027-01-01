# Data Governance, Stewardship & Privacy Reference

Companion reference for `de-pipeline-and-dq` (load on demand only when governance, privacy compliance, cataloging, or cross-domain ownership is in scope).

**Scope split:** Technical DQ gates (`freshness`, `completeness`, `uniqueness`, `nullability`, `referential integrity`, `DLQ`, `backfill/replay`) stay in `../SKILL.md`. This reference owns **organizational governance, stewardship, classification, privacy/regulatory compliance, and data-sharing SLAs**.

## 1. Ownership & Stewardship (RACI)

Assign explicit roles per critical dataset/domain — never leave shared tables ownerless:
- **Data Owner (Accountable):** business stakeholder approving access, retention, classification, and breaking-change impact.
- **Data Steward (Responsible):** maintains glossary definitions, business rules, DQ thresholds, and exception resolution.
- **Data Custodian / Engineer (Consulted/Executor):** implements pipelines, masking, RBAC, lineage, and DQ gates (`de-pipeline-and-dq`).
- **Consumers (Informed):** downstream BI/ML/API teams subscribing to versioned contracts and SLAs.

## 2. Data Classification Tiers

| Tier | Examples | Required Controls |
|---|---|---|
| **Public** | Published reports, open reference codes | Integrity & provenance only |
| **Internal** | Aggregated ops metrics, non-sensitive configs | Authenticated internal access |
| **Confidential** | Financials, partner terms, unreleased product data | RBAC least-privilege, audit logs, encryption |
| **Restricted / PII** | NIK/IDs, emails, phone, health, financial accounts, secrets | Strict need-to-know, tokenization/masking, consent/legal basis, zero raw logging/LLM prompt leaks |

*Note:* credentials, API keys, and `.env*` files are **never** ingested into analytical tables or vector stores.

## 3. Privacy & Compliance Checklist (UU PDP / GDPR Concepts)

*(Verify exact legal obligations with qualified legal/compliance stakeholders — mark unresolved legal interpretations `REQUIRES CONFIRMATION` or `UNKNOWN`, never present as legal advice.)*

- **Lawful basis & purpose limitation:** document why each PII field is collected and prohibit unauthorized secondary reuse (e.g., training LLMs/ML without basis).
- **Data minimization:** drop or pseudonymize unnecessary identifiers before Silver/Gold/ML layers.
- **Retention & deletion propagation:** define TTL per tier and verify delete/forget requests (`DSAR` / right-to-erasure) propagate across warehouses, backups, caches, ML datasets, and RAG vector indexes.
- **Cross-border & residency:** verify where data is stored and processed (including external LLM APIs/SaaS vendors).
- **Breach & audit trail:** log who accessed/exported Restricted/PII datasets and when (without logging raw values).

## 4. Data Catalog, Glossary & Sharing SLA

- Register dataset name, owner/steward, grain, canonical KPI/term definition (preventing two conflicting meanings of `active_user` or `revenue`), classification tier, upstream/downstream lineage, freshness SLA, and deprecation contact.
- Formalize cross-domain sharing via versioned data products/contracts; breaking schema edits follow an advance notice + migration window.

## 5. Checklist Additions to Pipeline Output

- [ ] Named Data Owner & Data Steward recorded.
- [ ] Every column classified (Public / Internal / Confidential / Restricted/PII).
- [ ] Legal basis, retention TTL, residency, and deletion-propagation path stated (or flagged `REQUIRES CONFIRMATION`).
- [ ] Glossary definitions reconciled with `business-analyst` KPI specs.
- [ ] Zero raw PII/secrets in logs, fixtures, DLQs, or unapproved external LLM prompts.
