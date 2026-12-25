---
name: karpathy-engineering-principles
description: Apply before writing, reviewing, or refactoring code to surface assumptions, simplify design, make surgical changes, and define verifiable goals.
---

# Engineering Principles (Karpathy Guidelines — ORION Edition)

Default quality filter scaled to task size, adapted from Andrej Karpathy's observations on common LLM coding pitfalls. **Tradeoff:** bias toward caution over speed; for trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

- Inspect relevant interfaces, patterns, and tests first.
- State material assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — do not pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop, name what is confusing, and ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was requested.
- No abstractions for single-use code.
- No speculative "flexibility" or "configurability" not asked for.
- No error handling for impossible scenarios.
- **Heuristic:** if you write 200 lines and it could be 50, rewrite it.
- **Smell test:** ask *"Would a senior engineer say this is overcomplicated?"* If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

- Every changed line must trace directly to the user's request, an accepted decision, a required dependency, or a failing test.
- Preserve existing style even if you would write it differently.
- Do not "improve" adjacent code, comments, or formatting; do not refactor what is not broken.
- If you notice unrelated dead code, mention it — do not delete it.
- Remove imports, variables, and helpers that **your** changes orphaned; do not delete pre-existing dead code unless asked.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Turn vague tasks into checkable outcomes:
- `"Add validation"` → `"Write tests for invalid inputs, then make them pass"`
- `"Fix the bug"` → `"Write a test that reproduces it, then make it pass"`
- `"Refactor X"` → `"Ensure tests pass before and after"`

For multi-step work, state a brief verification plan:

```text
1. [Step] -> verify: [observable check]
2. [Step] -> verify: [observable check]
```

## Adaptation, Safety & Output Artifact

Adapt these principles for analytics, statistics, documentation, and research; do not force code-centric rituals where they do not fit. Never bypass safety/credential rules or retry host-denied commands in pursuit of a quick fix.

- **Output Artifact:** minimal surgical diff (every changed line traced to the request) + brief assumptions list + observable verification results (or `NOT VERIFIED` with reason).
- For trivial tasks, skip unnecessary interviews or plans — this waives process ceremony only. **ORION's Universal Understanding Checkpoint (a short restate-and-confirm) still applies to every request, including trivial ones.**
