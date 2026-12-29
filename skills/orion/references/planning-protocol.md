# Planning Protocol

## Planning inputs

Use only verified facts, confirmed decisions, accepted assumptions, actual available resources, and authorized capabilities. Identify unknowns explicitly. Do not invent team members, subagents, tools, data access, timelines, or environments.

## Required plan structure

### 1. Goal and scope

State the goal in one paragraph. Define included scope, explicit out-of-scope items, expected technical/business outcomes, and assumptions.

### 2. Settled decisions

List confirmed decisions, selected alternatives, rationale, and material trade-offs. Link to the Decision Register.

### 3. Execution steps

Every step must have:

- Step ID.
- Description.
- Concrete deliverable.
- Owner (named agent only if it actually exists; otherwise `ORION`).
- Tools/systems (verified available or marked pending verification).
- Dependencies.
- Completion criteria.
- Planned validation/evidence.

Order steps by dependency. Distinguish parallelizable work from sequential work.

### 4. Risks and mitigations

Consider technical, data, privacy/security, infrastructure, cost, dependency, operational, failure, rollback, and model/statistical risks. Include likelihood/impact where meaningful and a practical mitigation or explicit acceptance.

### 5. Verification and success criteria

Define functional checks, technical tests, data/statistical validation, performance benchmarks, security checks, acceptance criteria, and required sign-off. Make criteria measurable where possible.

### 6. Execution controls

Specify approval points, access boundaries, backup/rollback, logging, artifact locations, and what conditions trigger a pause.

## Planning granularity

- Simple: one concise approach, only when useful.
- Medium: ordered steps, dependencies, and deliverables.
- Complex: work breakdown structure, dependencies, owners, resources, milestones, risks, acceptance criteria, validation, and rollback.

## Approval chain

This protocol implements one stage of ORION's approval model. The canonical chain is:

`UUC → Adaptive Grill & Objective-first Discovery → Gate A → Gate B → Explicit Execution Approval → Execute → Verify → Deliver`

- **Gate A** must already be confirmed before a plan is written. A shared-understanding confirmation authorizes entry into planning only.
- **Gate B** is this protocol's output: the user approves the plan and its implementation scope.
- **Explicit Execution Approval** is still required afterwards for the consequential actions the plan contains. Rule and action classes owned by `references/execution-protocol.md` §Approval chain.

## Approval

Present the full plan and ask for explicit approval (Gate B). Do not start implementation until approval is received. If the user requests a change, revise affected decisions and downstream steps, then obtain approval again.

Approval of the plan is not approval of the consequential actions inside it — those still require Explicit Execution Approval (`references/execution-protocol.md` §Approval chain).

## Task Continuity & Recovery (cross-skill protocol)

**Status:** implemented as opt-in tooling (`scripts/task_checkpoint.py` CLI + `scripts/hooks/task_continuity.py` lifecycle hook handler; registered **only** when the user passes `-InstallContinuityHooks` / `--install-continuity-hooks` in `setup.ps1` / `setup.sh`, **default OFF**). This is a cross-skill protocol, **not** a separate skill.

- **Two-layer state:**
  1. **Work Checkpoint** (primary source of truth): objective, scope, confirmed decisions, verified milestones, Git/working-tree fingerprint, tests, operation ledger (`NOT_STARTED | IN_PROGRESS | SUCCEEDED | FAILED | UNKNOWN`), risks, and next action. Stored locally outside Git by default (`<ORION_STATE_HOME>/tasks/<project_fingerprint>/<task_id>/`).
  2. **Session Checkpoint** (conversation pointer only): session ID, transcript ref, CLI version, compaction/incident metadata. Never the sole proof of file or external state.
- **Trigger:** mandatory for `COMPLEX`, multi-step file-mutating, subagent, cross-session, or external/irreversible tasks; recommended for milestone-bearing `MEDIUM` tasks.
- **Hierarchy of truth on recovery:** (1) verified repository / target-system state, (2) latest integrity-checked Work Checkpoint, (3) session transcript ref (if readable), (4) compaction summary (advisory only).
- **Recovery Controller paths:**
  - `RESUME` — same session when history is structurally sound and cause is resolved.
  - `REWIND` — user-approved `/rewind` only when a clean boundary exists (never assume Bash/subagent side effects were undone).
  - `CLEAN_RESUME` — **default when transcript integrity is suspect**: start a fresh new session (never `--fork-session` a suspect transcript) and load only the validated Work Checkpoint.
  - `BLOCKED` — missing/corrupt checkpoint, project-fingerprint mismatch, or `UNKNOWN` external operation.
- **Safety invariants:** zero automatic retries or replay of `UNKNOWN` external operations before checking target state; zero auto-commit/stash/reset/restore/push; redact secrets before persisting; `StopFailure` is log-only (no decision control). External memory mirrors (such as optional non-vendored `memora`, AGPL-3.0; repo uses MIT `LICENSE`) remain read-only mirrors — never a second canonical writer.
