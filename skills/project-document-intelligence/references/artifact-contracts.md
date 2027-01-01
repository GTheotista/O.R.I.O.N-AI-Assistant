# Artifact Contracts

Field-level definition and completeness gates for the two artifacts this skill produces.

## 1. Output files

| Artifact | Default filename | Location |
|---|---|---|
| Project Context Brief | `project-context-brief.md` | Alongside the source documents, unless the user specifies another location. |
| Requirement Traceability Matrix | `requirement-traceability-matrix.md` | Same location. |

If a file with that name already exists, do not overwrite it silently: read it, state that it exists and what differs, and write to a versioned name (`…-v2.md`) or ask. Overwriting is a destructive action and needs explicit approval.

## 2. Project Context Brief — sections

| Section | Required | Content |
|---|---|---|
| Identity | Yes | Project name, document set, extraction date, generator, scope of the analysis. |
| Business scenario | Yes | The problem, the objective, the stated success signals, the target users and stakeholders. |
| Scope | Yes | What is in scope, what is explicitly out of scope, and where the boundary is stated. |
| Document inventory | Yes | One row per source document: name, type, status from the manifest, and what it contributes. |
| System context | Yes | External actors and systems the documents mention, with their source. |
| Constraints & decisions | Yes | Timeline, budget, regulatory, organisational constraints, and the decisions the documents already record. |
| Requirement summary | Yes | Counts by type and priority, and the pointer to the matrix. Counts must match the matrix. |
| Conflicts & open questions | Yes | One line per conflict with severity, and the list of decision questions. |
| Assumptions | Yes | Every assumption the analysis rests on, marked as an assumption. |
| Gaps | Yes | Documents that needed OCR, unsupported formats, unreadable files, and topics the documents never cover. |
| Source references | Yes | Every document with its SHA-256 and what it supports. |
| Evidence status | Yes | The `Verified` / `Inferred` / `Unknown` split, with counts. |

Rules:
- Every claim carries a source. A sentence with no source in a factual section is a defect.
- The requirement counts must equal the matrix row counts. If they differ, the brief is wrong.
- The brief is a navigation aid, not the requirement list. It points to the matrix; it does not duplicate it.

## 3. Requirement Traceability Matrix — sections

| Section | Required | Content |
|---|---|---|
| Header | Yes | Project, document set, generation date, method, and the statement that the matrix is derived from the documents. |
| Legend | Yes | Column meanings, evidence labels, priority values, status values. |
| Functional requirements | Yes | One row per FR. |
| Non-functional requirements | Yes | One row per NFR. |
| Conflict register | Yes | One entry per conflict from stage 5. |
| Gaps & open questions | Yes | `Q-…` entries, including documents that could not be read. |

### Matrix columns

| Column | Content | Empty allowed? |
|---|---|---|
| `ID` | `FR-001` / `NFR-001` | No |
| `Requirement` | The obligation, in one or two sentences, qualifier preserved | No |
| `Type` | `FR` / `NFR` | No |
| `Category` | Sub-type from the taxonomy | No |
| `Priority` | `Must` / `Should` / `Could` / `Unprioritised` | No |
| `Source Doc` | File name of the originating document | No |
| `Source Loc` | Page, slide, section or line anchor | No |
| `Evidence` | `Verified` / `Inferred` / `Unknown` | No |
| `Verification Method` | `Test` / `Inspection` / `Demonstration` / `Analysis` / `Benchmark` / `Audit` / `Unspecified` | No |
| `Status` | `Stated` / `Inferred` / `Conflict` / `Unverified` / `Out of scope` | No |
| `Notes` | Modality drift, related IDs, conflicts referencing this row, reason for `Unprioritised` | Yes |

### Conflict register columns

| Column | Content |
|---|---|
| `ID` | `C-01` |
| `Type` | Conflict type from the taxonomy |
| `Severity` | Critical / High / Medium / Low |
| `Topic` | Short phrase |
| `Position A` | Statement + document + location + requirement ID |
| `Position B` | Statement + document + location + requirement ID |
| `Impact` | Consequence if unresolved |
| `Proposed Resolution` | Recommendation + the decision required |
| `Status` | `Open` / `Resolved` (with citation) |
| `Owner` | Role that can decide, when known |

### Gaps section columns

`ID` (`Q-01`), `Question or Gap`, `Why it matters`, `Related` (requirement or document ID), `Owner`.

## 4. Completeness gates

Run these before reporting the artifacts as produced. A failing gate is either fixed or reported.

1. Every source document in the manifest appears in the brief's document inventory, with its status.
2. Every requirement row has a non-empty `Source Doc`, `Source Loc` and `Evidence`.
3. Every `Source Loc` anchor points at content that was actually read — no invented page numbers.
4. No row has more than one obligation; no duplicate IDs.
5. The brief's counts equal the matrix's row counts, split by type and by priority.
6. Every conflict has both positions cited and a status of `Open` unless a resolution source is cited.
7. Every document that failed, needed OCR or was unsupported appears in the gaps section.
8. No credential-like value is reproduced anywhere in either artifact.
9. The matrix's `Status` column distinguishes `Stated` from `Inferred`; no inferred requirement is presented as stated.
10. The two files are internally consistent: a requirement ID referenced in the brief exists in the matrix, and a conflict ID referenced in the matrix exists in the register.

## 5. Final report shape

Report to the user, in this order:

1. **Outcome** — what was produced, with the exact output paths.
2. **Documents processed** — count processed, skipped, and why.
3. **Requirements** — counts by type and priority.
4. **Conflicts** — count by severity, and which need a decision first.
5. **Gaps** — documents that need OCR, unsupported formats, and open questions.
6. **Method & limits** — which extraction backends actually ran, which fallback was used, what was inferred, and what was not read.
7. **Boundaries of this report** — what is not verified: the behaviour of the artifacts has not been checked against the source documents by an independent reviewer, and the extraction confidence of fallback-parsed files is lower than for primary-backend files.

## 6. Versioning

When the artifacts are regenerated after the documents change:

- keep the previous version under a versioned name rather than overwriting it;
- record in the header what changed since the previous version and which documents changed (by SHA-256);
- keep requirement IDs stable across versions, so a diff of two matrices is meaningful.
