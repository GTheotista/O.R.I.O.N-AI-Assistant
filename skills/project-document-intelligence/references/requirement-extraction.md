# Requirement Extraction

How a sentence in a document becomes a requirement row with an ID, a type, a priority and a source.

## 1. What counts as a requirement

A requirement is a statement the project must satisfy. It is not a description of the past, a wish, a market claim, or an implementation suggestion dressed as a constraint.

Included:
- "The system must process at least 500 invoices per minute."
- "Response time must not exceed 2 seconds at p95."
- "All PII is encrypted at rest."
- "Users can export the report to CSV."

Excluded (record them as context, not requirements):
- Background, history, motivation without an obligation.
- Aspirations with no testable signal ("must be user friendly").
- Vendor marketing statements ("best-in-class platform").
- Questions, TODO items and open decisions.
- The analyst's own suggestions. If a requirement is your inference, it goes in the matrix marked `Inferred` and never as a stated one.

## 2. Types

**Functional (FR)** — observable behaviour of the system or the process.

| Sub-type | Example |
|---|---|
| Capability | The system can generate a monthly reconciliation report. |
| Business rule | Invoices older than 90 days are flagged as overdue. |
| Workflow / process | Finance approves before payment is released. |
| Data management | Customer identifiers are stored once and referenced. |
| Integration | The platform sends status updates to the ERP. |
| Reporting | Ops can see the queue depth per region. |
| Access control | Only the finance lead can approve a manual adjustment. |

**Non-functional (NFR)** — the quality attributes the solution must hold.

| Category | What to capture |
|---|---|
| Performance | Latency, throughput, batch window, volume limits, response time percentiles. |
| Availability / reliability | Uptime target, failover, RTO/RPO, retry and recovery behaviour. |
| Scalability | User count, document size, data growth, environment count. |
| Security | Authentication, authorisation, encryption, audit trail, key management. |
| Privacy / compliance | Data classification, GDPR/retention, residency, regulatory obligations. |
| Usability | Accessibility, localisation, supported devices, user roles. |
| Maintainability | Modularity, test coverage, documentation, environment parity. |
| Operability | Monitoring, logging, alerting, runbooks, deployment cadence. |
| Data quality | Accuracy, completeness, freshness, validation rules. |
| Portability / interoperability | Formats, protocols, API versioning, vendor lock-in. |

A statement can carry both: "The approval service must accept requests from the ERP" is FR (integration) with an NFR attached (availability of the endpoint).

## 3. ID scheme

Stable, ASCII, gapless within one run.

- Functional: `FR-001`, `FR-002`, …
- Non-functional: `NFR-001`, `NFR-002`, …
- Conflicts: `C-01`, `C-02`, … (assigned in stage 5)
- Gaps and open questions: `Q-01`, `Q-02`, …

Never renumber an existing ID to "tidy up" the list. If a requirement is withdrawn, mark it `Withdrawn` and keep the ID. IDs are referenced by conflicts, questions and downstream reports; renumbering breaks those links.

## 4. Priority

Use these four values and state the reason in `Notes` when it is not obvious:

| Priority | Meaning |
|---|---|
| `Must` | The project fails or is non-compliant without it. |
| `Should` | Important; there is a workable degradation if it is deferred. |
| `Could` | Valuable but not blocking. |
| `Unprioritised` | The document states the requirement but no priority — do not invent one. |

Priority comes from the document when it states one (MoSCoW, "P1", "critical", "must-have"). When it does not, mark `Unprioritised`. Inferring a priority is a judgment call that belongs to the business, not to the extraction.

## 5. Evidence and confidence

| Label | Meaning |
|---|---|
| `Verified` | The requirement text appears in the cited document at the cited location. |
| `Inferred` | Derived from the document's description of intent or behaviour, not stated as an obligation. |
| `Unknown` | Cannot be established from the available documents. |

Every row carries exactly one label. A requirement with no evidence label is an incomplete row.

## 6. Writing the requirement statement

- One obligation per row. If a sentence contains two obligations ("must import invoices and validate them"), split it into two rows sharing the same source location.
- Use the source's own vocabulary where a domain term matters. Do not translate a defined term into your own wording.
- Keep the qualifier: "must", "should", "may" and their quantifiers ("at least 500", "within 2 seconds", "for all tenants except …") are part of the requirement. Dropping a qualifier silently strengthens or weakens it.
- Record the threshold exactly. "2 seconds" and "2 minutes" are different requirements.

## 7. Verification method

One of: `Test`, `Inspection`, `Demonstration`, `Analysis`, `Benchmark`, `Audit`, `Unspecified`. Choose the method that matches the requirement type — a latency target is verified by benchmark, a usability rule by inspection or demonstration. When the documents say nothing about how it is verified, use `Unspecified`; that is a finding, not a gap in your work.

## 8. Status

`Stated` (in the documents), `Inferred`, `Conflict` (a conflict entry references this row), `Unverified` (no verification method defined), `Out of scope` (explicitly excluded by the documents).

## 9. Extraction heuristics

1. Scan for normative language: *must, shall, should, required, mandatory, wajib, harus, seharusnya, dib#__wajib, minimum, at least, maximum, not exceed, within*.
2. Scan for measurable values: numbers with units, percentages, time windows, counts. These usually mark an NFR.
3. Scan for negatives: *must not, no more than, tidak boleh, dilarang* — these are the most easily dropped requirements.
4. Scan headings: requirements often live in tables and numbered lists under a heading that states the scope.
5. Scan tables: a column headed "Requirement" or "Kebutuhan" is a requirements table; take each row.
6. Watch for modal drift across a document: the same rule stated as "must" in one section and "may" in another is a conflict candidate (stage 5), not a detail.
7. Deprecated or superseded content: if the document marks a section as obsolete, do not extract it as an active requirement; record it as a historical note.
8. When the same requirement appears in several documents, extract it once and cite all its sources in one row. Do not duplicate the row per document.

## 10. Anti-patterns

| Anti-pattern | Why it is wrong | Instead |
|---|---|---|
| Inventing a requirement to fill a category | The matrix becomes fiction | Leave the row out; list it as a gap |
| Merging five obligations into one row | Nothing can be verified or traced | Split per obligation |
| Dropping the qualifier | The requirement silently changes | Keep "at least", "within", "except" |
| Assigning a priority the document never stated | Overwrites a business decision | `Unprioritised` |
| Citing the document without a location | Not checkable | Anchor to page, slide, section or line |
| Treating a diagram label as a requirement | A figure is not an obligation | Record as context |
| Marking everything `Verified` | Verification becomes meaningless | Use `Inferred` and `Unknown` honestly |
