---
name: test-driven-development
description: Use for new or changed software behavior and bug fixes; establish a failing test, implement the smallest change, then refactor while keeping tests green.
---

# Test-Driven Development

1. **Red:** write a minimal failing test capturing the exact required behavior or bug reproduction.
2. **Verify failure:** run it and confirm it fails **for the expected reason** (not a typo/import error).
3. **Green:** write the smallest implementation that makes the test pass.
4. **Verify pass:** run the targeted test plus affected regression tests.
5. **Refactor:** clean up only what your changes touched while keeping all tests green.

```text
Example: "Fix negative discount bug"
1. Red   : test_negative_discount_raises() -> FAIL (returns 110 instead of ValueError)
2. Green : guard `if discount < 0: raise ValueError(...)`
3. Verify: pytest test_pricing.py -> PASS (all tests green)
```

## Test Quality

- Test observable behavior and edge cases, not private implementation details.
- Keep tests deterministic, fast, isolated, and independent of external networks/credentials.
- Use minimal fixtures representing real failure shapes (empty inputs, nulls, duplicates, boundary values).

## Data / ML / SQL Adaptation

When classical unit tests are insufficient, encode executable checks: schema & grain assertions, duplicate/null bounds, idempotency (run twice → identical state), leakage-free split assertions, known-answer toy fixtures, and regression metrics against a pinned baseline.

## Anti-Patterns & Output Artifact

- **Never** write tests that merely mirror implementation lines, depend on live network/credentials, or pass silently when assertions are skipped. Never wrap/retry host-denied test runners; report `BLOCKED`.
- **Output Artifact:** failing reproduction output (before) + minimal patch + passing test/regression output (after), or explicit `TDD skipped` rationale with alternative check.

## Exceptions

When no meaningful automated seam exists (pure prose docs, exploratory notebooks), state why TDD is skipped and supply alternative observable verification (e.g., `orion-selfcheck.py`, reconciled control total, or manual inspection).
