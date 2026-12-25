# Grill / Interview Template

> **Form only.** This artifact records what the Grill produced; it does not define the Grill.
> The procedure is owned by `references/adaptive-grill.md`; the objective-first rule, the Decision
> Frontier, and the classification rules live there. Status values come from the canonical
> vocabulary — `references/operating-principles.md` §Status vocabulary.

## Task classification

- Complexity: `SIMPLE | MEDIUM | COMPLEX`
- Why:
- Risk / consequence:
- Known context inspected:

## Round 0 — Primary objective

- Objective (user's own words):
- Success signal — how the user judges it achieved:
- Audience / consumer:
- Scope signals observed (repo, folder, open file) — treated as weak context, not scope:
- Objective confirmed: `PENDING | CONFIRMED`

## Objective and outcome

- User objective:
- Intended users/stakeholders:
- Current state:
- Desired state:
- Deliverables:
- Success criteria:

## Scope

- Included:
- Explicitly excluded:
- Constraints:
- Dependencies:
- Data/security considerations:

## Decision Frontier — Round [N]

> Record only the decisions of this round and their outcome. The rules for building the Design Tree
> and computing the frontier are owned by `references/design-tree-decision-frontier.md`.

### D-[ID] — [Decision title]

**Why this matters:**  
**Prerequisites:**  
**Options:**
1. [Option A]
2. [Option B]
3. Other / specify

**Recommendation:** [Option]  
**Rationale:** [Brief reason]  
**Status:** `OPEN | PROPOSED`

## User responses and updates

- Response summary:
- Decisions confirmed:
- Decisions still open:
- Contradictions / follow-ups:
- Next frontier:

## Shared-understanding confirmation

- Objective and scope restated:
- Confirmed requirements/decisions:
- Assumptions and unresolved non-blocking items:
- Deliverables and acceptance criteria:

**Approval question:** Does this accurately represent our shared understanding, and may ORION proceed to the planning phase?  
**User response:** `PENDING | CONFIRMED | REVISE`

## Approval chain state

> The four layers are independent and their rules are owned by `references/execution-protocol.md`
> §Approval chain. This template records state only.

- UUC (understanding confirmed): `PENDING | CONFIRMED`
- Gate A (shared understanding): `PENDING | CONFIRMED | REVISE`
- Gate B (execution plan approval): `NOT REQUIRED | PENDING | APPROVED | REVISION_REQUIRED`
- Explicit Execution Approval (action-level): `NOT REQUIRED | NOT REQUESTED | PENDING | GRANTED | REFUSED`
