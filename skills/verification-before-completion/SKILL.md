---
name: verification-before-completion
description: Use when about to claim a task, fix, test suite, build, release, or deployment is complete; require fresh evidence from the relevant verification command.
---

# Verification Before Completion

Owner agent: `orion-orchestrator` (enforced across all roles before completion claims).

**Evidence before claims.** Never convert a partial check into a global completion claim.

## 1. Required Verification Loop

1. Name the acceptance criterion being claimed.
2. Identify the exact command, query, test, or artifact check that proves it.
3. Run the relevant check **freshly** in the current environment.
4. Read the full output, exit code, warnings, and failure count.
5. Compare observed results strictly against the claimed scope.
6. Disclose checks **not** run, skipped tests, flaky behavior, and remaining limitations.

## 2. Claim-to-Evidence Map

- **“Tests pass”** → fresh test command output with 0 failures (not an earlier run).
- **“Build succeeds”** → fresh build exit code 0.
- **“Bug fixed”** → failing reproduction before + passing regression after.
- **“Git synchronized”** → observed `branch`, commit hash, push outcome, and `git status -sb`.
- **“Indexed”** → actual build command output + query check.
- **“Deployed”** → observable deployment status from an authorized command/endpoint.

## 3. When Verification Cannot Run

Report `NOT VERIFIED` (or `BLOCKED` if denied/missing dependency) with a concise block:

```text
Claim       : <what could not be verified>
Status      : NOT VERIFIED | BLOCKED
Reason      : <exact denial/missing tool/environment limit>
Alternative : <what WAS checked, or command for user to run>
```

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Reusing stale test output from an earlier commit; claiming "done" from a linter/static check alone; ignoring warnings or skipped tests; wrapping host-denied verification commands.
- **Failure handling:** If verification fails or cannot run, keep status `COMPLETED` (not `VALIDATED`) or `BLOCKED` and emit the claim-to-evidence gap list.

## Boundaries & Output Artifact

- **Not for:** replacing independent review (`code-review-cycle`). Always redact secrets/tokens when quoting command output. On host denial, stop immediately and report `BLOCKED` (never wrap/retry).
- **Output Artifact:** claim-to-evidence list mapping each acceptance criterion to fresh command output/exit code, plus explicit checks **not** run.
