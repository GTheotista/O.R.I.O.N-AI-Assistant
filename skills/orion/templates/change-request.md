# Change Request

> **Mandatory artifact.** Emit this block **before** applying a change that crosses the
> change-control trigger. Canonical rule: `references/execution-protocol.md` §Change control.
> Do not apply the change until the approver has answered — silence, ambiguity, or a partial
> answer is not approval.
>
> Status values are the canonical **Gate** namespace — `references/operating-principles.md`
> §Status vocabulary: `NOT REQUIRED` · `NOT REQUESTED` · `PENDING` · `CONFIRMED` · `REVISE` ·
> `APPROVED` · `REVISION_REQUIRED` · `GRANTED` · `REFUSED`.

**Change Request ID:** `CR-<NN>`
**Raised at:** `<YYYY-MM-DD HH:MM TZ>`
**Raised by:** `<ORION | agent | role>`
**Approver:** `<the person entitled to approve>`
**Status:** `PENDING` — one of `NOT REQUIRED`, `NOT REQUESTED`, `PENDING`, `CONFIRMED`, `REVISE`, `APPROVED`, `REVISION_REQUIRED`, `GRANTED`, `REFUSED`
**Related plan / step:** `<plan ID> · <step ID>`

---

## 1. Change — what is proposed

<One paragraph. Name the concrete change: the files, behaviour, artifact, or contract affected.
State it as a proposal, not as work already done.>

## 2. Impact — what it affects

State the effect on each dimension that applies, and write `none` for the ones that do not.

| Dimension | Impact |
|---|---|
| Scope / deliverables | |
| Architecture / core technology choice | |
| Cost, compute, or resource consumption | |
| Data access, privacy, retention, or governance | |
| Security posture or external exposure | |
| Production systems or external stakeholders | |
| Dependencies, success criteria, or rollback approach | |
| Acceptance criteria affected | |

## 3. Options — what could be done instead

| Option | Description | Trade-off / risk |
|---|---|---|
| A | | |
| B | | |

**Recommended:** `<option>` — `<rationale>`

## 4. Explicit ask — the decision requested

> `<One explicit question the approver can answer. Do not bury the decision inside context.>`

**Answer requested:** `GRANTED` | `REFUSED` | `PENDING` (record any conditions separately in the notes column below)

---

## Approval record

| Field | Value |
|---|---|
| Decision | `<PENDING | GRANTED | REFUSED>` |
| Decided by | `<name>` |
| Decided at | `<YYYY-MM-DD HH:MM TZ>` |
| Conditions / notes | `<...>` |
| Applied at | `<timestamp · file · commit>` |

---

**Scope of this approval.** It applies only to the change described in §1. An instruction received
while execution is in progress is a *request to change scope*, not approval of the changed scope.
Approval of a plan is not approval of the consequential actions inside it — see
`references/execution-protocol.md` §Approval chain.
