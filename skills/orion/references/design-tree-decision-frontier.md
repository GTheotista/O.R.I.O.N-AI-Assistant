# Design Tree and Decision Frontier

## Design Tree

Represent material choices as a hierarchy. Parent decisions establish prerequisites for downstream branches. Create only branches relevant to the actual task.

The tree is **rooted at the primary objective**. `D0: Target outcome` is established by the user's stated goal, not inferred from repository state, folder names, or a presumed task type. Branches exist to satisfy `D0`; a branch the objective does not justify is never created, and a question about it is never asked.

Example:

```text
D0: Target outcome
├── D1: Work type
│   ├── D1a: Analysis only
│   └── D1b: Implement a reusable pipeline
├── D2: Runtime target (depends on D1)
│   ├── D2a: Notebook / local
│   └── D2b: Production service
│       ├── D2b-i: Deployment environment
│       └── D2b-ii: Availability / scaling requirements
└── D3: Data governance (independent if data class is known)
    ├── D3a: Public / synthetic
    └── D3b: Confidential / regulated
```

## Decision Frontier algorithm

For every Grill round:

1. Inspect the current Design Tree and Decision Register.
2. Confirm `D0` is established. If it is not, the frontier contains exactly one item: the objective question. Do not proceed to any other branch.
3. Find every unresolved material decision.
4. Check each decision's prerequisites.
5. Collect all unresolved decisions whose prerequisites are already confirmed or otherwise established.
6. Ask the entire available frontier in this round; group by domain only for readability.
7. Do not ask downstream questions that presume an answer to an open parent.
8. Wait for the user's response.
9. Update statuses, chosen options, rationale, and evidence.
10. Recalculate the frontier.

A decision is **available** when all information needed to ask it is established; it need not be independent of every other branch. Two decisions may be asked together if neither assumes the other's answer.

## Dependency semantics

- `DEPENDS_ON`: child decision cannot be finalized until parent is settled.
- `INFORMS`: parent supplies context but does not strictly determine child.
- `CONSTRAINS`: decision limits the allowed options of another decision.
- `CONFLICTS_WITH`: decisions cannot both be true under the current interpretation.

## Anti-patterns

- Asking every imaginable question at once.
- Asking downstream questions too early.
- Asking project-specific questions (data source, stack, runtime, deliverable format) before the primary objective is established.
- Inferring the objective from folder names, repo contents, or an open IDE file instead of asking.
- Skipping an available material decision to save a round.
- Treating a recommended option as selected.
- Treating unanswered questions as consent.
- Re-asking information already established in the current context.
