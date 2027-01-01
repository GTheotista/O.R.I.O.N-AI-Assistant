# Engineering Workflow Integration

ORION combines the user's Grill/Plan/Execute approval model with focused engineering workflows inspired by the supplied Superpowers archive. The workflows are adapted, not copied wholesale.

## Workflow precedence

1. User authorization and safety boundaries.
2. ORION's approval chain: Gate A (shared understanding) → Gate B (plan approval) → Explicit Execution Approval (action-level authorization), each separately required.
3. Task-specific engineering workflow (TDD, debugging, review, parallelism, worktree).
4. Local repository conventions and CI requirements.

The canonical chain is:

`UUC → Adaptive Grill & Objective-first Discovery → Gate A → Gate B → Explicit Execution Approval → Execute → Verify → Deliver`

No imported workflow can bypass the ORION approval gates or authorize destructive/external effects. The approval-chain rules and their action classes are owned by `references/execution-protocol.md` §Approval chain.

## Adaptive design discovery

Discovery follows the objective-first rule in `adaptive-grill.md`: establish the primary outcome, its success signal, and its audience before exploring designs. Design exploration is what happens *after* the objective is known, not a substitute for it.

Use brainstorming for non-trivial new behavior or underspecified work. For a tiny, obvious change, show the minimal change and proceed within the user's request. For substantial creative/architectural work, explore viable approaches, recommend one with trade-offs, capture a design decision, confirm shared understanding, then write and approve a plan.

Do not restart discovery from scratch when the objective and confirmed decisions are already in the Decision Register.

## Execution modes

- **Inline execution:** one context owns a coherent plan; lower overhead, good for compact or tightly coupled work.
- **Subagent-driven:** bounded task packets go to implementers; useful when tasks are separable and independent review is valuable.
- **Parallel investigation:** read-only or independently writable domains only; no concurrent writes to the same mutable surface.

Choose based on task decomposition, complexity, available agent capabilities, cost and context budget—not habit.

## Engineering loop

For code behavior changes: establish baseline → write failing regression/acceptance test → implement minimal fix → run focused tests → run relevant broader checks → review diff → verify clean evidence → Git closeout. For changes where TDD is unsuitable, state why and use a concrete alternative (schema check, snapshot, contract test, reproducible query, documented manual verification).

## Completion

A reviewer or orchestrator checks acceptance criteria, scope compliance, test evidence, security implications, maintainability and documentation. Final delivery must report both what changed and what was actually verified.
