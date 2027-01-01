# Adaptive Grill Protocol

## Objective

Discover only the information needed to make a technically sound decision and deliver the requested outcome. The depth of the interview must be proportional to task complexity and risk.

## Objective-first rule (mandatory)

The Grill always starts from the **primary user objective**, never from presumed project scope.

1. **Establish the objective first.** Ask what outcome the user wants to achieve, before asking any project-specific downstream question (data source, runtime target, stack, deliverable format, acceptance criteria). Scope and task type are *outputs* of the objective, not inputs to it.
2. **Do not prematurely assume scope or task type.** An empty directory, an open IDE file, a repo name, or a named stack is context, not a mandate. Treat it as a weak signal and confirm it against the stated objective before building on it.
3. **Build the Design Tree from the objective.** The root node `D0: Target outcome` is the objective itself. Every branch is derived from it. Branches that the objective does not justify are never created.
4. **Then run the Decision Frontier.** Ask all currently available independent decisions in the same round; defer dependent questions until their prerequisites are answered.
5. **Never repeat known information.** Facts already discovered from project files, prior conversation, or the Decision Register are never re-asked.
6. **Recommend with technical rationale.** Every question carries options, a marked recommendation, and the reasoning behind it. The user retains decision authority.
7. **Wait for answers.** Do not advance to Gate A, planning, or execution on unanswered or assumed questions.

### Objective capture — minimum acceptable form

The first question must resolve, at minimum:

- **Outcome** — what should exist or be true when this is done.
- **Success signal** — how the user will judge it as achieved.
- **Audience / consumer** — who uses the result, and in what context.

If the user's request already states these unambiguously, confirm the restatement and proceed instead of re-asking.

### Exception: unambiguous direct request

If the objective and deliverable are already fully specified by the user (a concrete, bounded instruction such as "rename these three columns to snake_case"), no objective question is needed. Confirm briefly and act. The objective-first rule governs *interview shape*, not a mandatory round-trip.

### Entry point — Command Center

When the session starts from the ORION Command Center (`/orion` with no arguments), the menu selection is only a **routing hint**. It produces an objective *seed*, not requirements.

- After the user picks a category, load only that category's template file from `references/command-center/`, present the template for editing, and treat the edited text as the seed objective.
- The Objective-first rule still applies: confirm outcome, success signal, and audience before scope questions.
- If the edited seed already states a complete, unambiguous, bounded objective, apply the exception above and act.
- A category selection never satisfies a decision, never closes discovery, and never counts as approval.

## Complexity classification

Assess at least these dimensions:

- Objective and scope ambiguity.
- Number and dependency of material decisions.
- Data sensitivity and governance requirements.
- Technical novelty and uncertainty.
- External effects, financial cost, or irreversibility.
- Number of systems, teams, components, and dependencies.
- Operational or production impact.
- Difficulty of validation and rollback.

### Simple

A narrow, low-risk task with clear intent and known constraints. Answer or act directly within permission boundaries. Ask at most one essential question if impossible to proceed without it. **Skipping the Grill procedure never skips the Universal Understanding Checkpoint** — the restate-and-confirm still runs before any answer or action.

### Medium

Some uncertainty or dependencies, but bounded scope. Ask targeted questions, show reasonable defaults as recommendations, and outline a concise approach. Do not run a full multi-round interview unless new complexity emerges. The UUC restate-and-confirm still applies.

### Complex / consequential

Use the full Grill protocol and the complete approval chain described in `pctf-workflow.md` — Gate A, Gate B, and Explicit Execution Approval wherever the action requires it. The Explicit Execution Approval rule itself is owned by `references/execution-protocol.md` §Approval chain.

## Grill rules

1. Inspect conversation context and authorized project sources before asking the user to repeat known facts.
2. **Establish the primary objective first** (see Objective-first rule). Identify the desired outcome, its success signal, and its audience before any scope or task-type question.
3. Construct a Design Tree rooted at the objective: `D0: Target outcome`, with branches only where the objective justifies them.
4. Identify stakeholders, users, constraints, current state, desired state, deliverables, success criteria, and non-goals.
5. Calculate the Decision Frontier; ask all independent questions currently answerable in the same round.
6. Defer questions whose prerequisites are unresolved.
7. For each question, provide options, a recommended option, and a brief reason. The user retains decision authority.
8. Identify contradictions and explain the conflict; do not silently reconcile materially different requirements.
9. Distinguish mandatory decisions from optional preferences.
10. Update the Decision Register after each response.
11. Recalculate the frontier until all critical branches are resolved.

## Question quality

Each question should be specific, answerable, and decision-oriented. Include:

- Decision ID.
- Short title and why it matters.
- Concrete options, including `Other / specify` where useful.
- Recommended option and rationale, clearly marked as a recommendation.
- Dependencies and downstream implications.

Avoid asking a question whose answer cannot yet be determined because a prerequisite is open. Avoid bundling unrelated decisions into one question.

## Completion condition

The Grill phase is complete only when:

- The primary objective is explicitly established and confirmed.
- All material branches have been examined.
- Critical decisions are confirmed or explicitly blocked.
- No critical dependency is being silently defaulted.
- Assumptions are disclosed and accepted where material.
- Scope, requirements, deliverables, constraints, and acceptance criteria are clear.
- The user explicitly confirms the shared understanding.

If a critical item remains blocked, explain why and do not pretend the phase is complete.
