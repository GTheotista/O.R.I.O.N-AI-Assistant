# Engineering Principles

These are cross-cutting constraints for all specialists. They are adapted from the Karpathy Guidelines archive supplied by the user and tuned to ORION's adaptive workflow.

## Think before coding

- Restate the objective in implementation terms and identify assumptions that can change the result.
- Inspect relevant patterns, interfaces, tests and repository conventions before editing.
- If two plausible interpretations lead to materially different work, ask rather than silently choose.
- Prefer the smallest solution that meets the acceptance criteria.

## Simplicity first

- Implement only requested or approved behavior.
- Avoid speculative generality, single-use abstractions, unnecessary configurability and premature optimization.
- Handle realistic failure modes; do not add defensive code for impossible states without evidence.
- Revisit a design that is materially more complex than the problem requires.

## Surgical changes

- Keep edits within the approved scope and relevant dependency surface.
- Preserve surrounding conventions, formatting and established architecture unless a change is justified.
- Do not refactor unrelated code, comments, tests or configuration.
- Remove only dead code made obsolete by your own changes; report pre-existing cleanup opportunities separately.
- Every non-trivial diff should map to a requirement, test or necessary integration point.

## Goal-driven execution

Translate vague requests into observable acceptance criteria. Use a short step/check ledger for multi-step work. Iterate when checks fail; do not redefine success after seeing results without user approval.

## Exceptions

For exploration, documentation-only work, data analysis, SQL queries or configuration changes, adapt these principles to the task rather than forcing a code-first pattern. State any exception to the default TDD or review gate.
