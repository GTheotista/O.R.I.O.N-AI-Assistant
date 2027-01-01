# Conflict Analysis

A conflict is a place where two documents cannot both be satisfied as written, or where they describe the same thing differently. This stage finds and characterises conflicts. It does not resolve them — the resolution belongs to the business owner.

## 1. Conflict types

| Type | What it looks like | Typical source pair |
|---|---|---|
| Scope | One document includes a capability another excludes | SRS vs. scope memo |
| Value / threshold | Same parameter, different number: 2 s vs 5 s, 10k vs 50k | Architecture vs. NFR doc |
| Terminology | Same entity named differently, or one name for two entities | Glossary vs. functional spec |
| Modality | The same rule is *must* in one document and *may* in another | Draft vs. approved spec |
| Timeline | Milestones or phases that cannot both hold | Roadmap vs. contract |
| Data | Schema, ownership, retention or classification that disagree | Data policy vs. data model |
| Compliance / legal | A design constraint that violates a stated regulatory rule | Security policy vs. solution design |
| Dependency | Document A assumes an integration that document B defers | Vendor doc vs. plan |
| Coverage | A document is silent where another is specific — an omission, not a contradiction | Anything vs. anything |

`Coverage` is recorded as a gap (`Q-…`), not as a conflict, unless the omission makes one of the two documents unimplementable.

## 2. Severity rubric

| Severity | Test | Example |
|---|---|---|
| `Critical` | Implementing one side would breach a legal, security or contractual obligation, or make the project impossible | Data retention conflict with a regulatory cap |
| `High` | The two sides cannot both be delivered within the stated constraints; a decision is required before build | Two different peak throughput targets on the same pipeline |
| `Medium` | The result is rework or ambiguity but a sensible default exists | Missing timeout value in one doc while another specifies 30 s |
| `Low` | Terminology or documentation drift with no build impact | Two names for the same entity |

Severity reflects consequence, not how many documents mention it.

## 3. Comparison procedure

1. **Index by topic.** Build a topic index across all extracted requirements: business capability, entity, non-functional attribute, milestone, data object.
2. **Pair the topics.** For each topic, compare across documents. Requirements that appear once can still conflict with a constraint expressed elsewhere (an NFR doc can contradict a functional doc without repeating it).
3. **Test for mutual satisfiability.** Can both statements hold at once? If yes, there is no conflict — record them as related requirements instead.
4. **Check the modality and the qualifier.** Modality drift ("must" vs "may") and dropped qualifiers ("at least" vs "exactly") are conflicts even when the numbers agree.
5. **Do not trust order.** The document that appears last in the file list is not the authority. Authority comes from document type, stated version, approval status and date — and when those are absent, the conflict stays open.
6. **Do not manufacture conflicts.** Wording differences that do not change what must be built are not conflicts. Document them as terminology notes if they matter.

## 4. Conflict record

Each conflict gets an entry with:

| Field | Content |
|---|---|
| `ID` | `C-01`, `C-02`, … |
| `Type` | One of the types above. |
| `Severity` | Critical / High / Medium / Low. |
| `Topic` | What the conflict is about, in one phrase. |
| `Position A` | The statement, with its document and location, and the requirement ID it belongs to. |
| `Position B` | Same. |
| `Why it matters` | The concrete consequence of leaving it unresolved. |
| `Proposed resolution` | A recommendation **and** the decision it requires from the owner. |
| `Status` | `Open` (default) or `Resolved` — only ever set to `Resolved` when a document or the user states the resolution, with that source cited. |
| `Owner` | Who can decide, when the documents name a role. |

Rules for the record:
- Both positions are stated in the documents' own terms, with citations. A position is never paraphrased into something the document does not say.
- Never resolve silently. `Status: Resolved` requires a citation to a document or a recorded human decision.
- Never delete a conflict because one side looks obviously right. An obvious conflict still needs a decision, and the decision needs a record.
- A conflict between a document and itself (two sections of the same file) is recorded the same way, with both locations.

## 5. Resolution protocol

1. Establish the source of truth. Order of preference: an approved/issued document over a draft; a later revision over an earlier one; a specific contract or regulation over a general description; a signed decision record over a meeting note.
2. When authority is clear, state the resolution, the authoritative source, and the document(s) that must be updated to match.
3. When authority is not clear, convert the conflict into a decision question (`Q-…`) addressed to the named owner, with the options and their consequences. The question is a deliverable, not a failure.
4. When the conflict blocks other work (a threshold affects a design that has already started), raise its severity.

## 6. Output

- Conflict register in the Requirement Traceability Matrix (section "Conflict register").
- One-line summary per conflict in the Project Context Brief ("Conflicts & open questions").
- The count by severity in the final report.
- The decision questions in the brief's gap section, so they are visible to someone who never opens the matrix.

## 7. Anti-patterns

| Anti-pattern | Instead |
|---|---|
| Picking the "newer" document as right without checking its status | Establish authority explicitly; when unclear, raise a question |
| Reporting a conflict without both citations | Both positions must be checkable |
| Softening a critical conflict into a "note" | Severity follows consequence |
| Fixing the conflict by editing the matrix so it no longer appears | The matrix records the documents; it does not hide them |
| Reporting zero conflicts as a quality signal | A conflict-free set usually means the comparison was too shallow — say what was compared |
