---
name: claude-api-error-triage
description: Use when diagnosing Claude/Anthropic API errors surfaced by Claude Code (HTTP 400
  categories A-F, UNKNOWN, or routing non-400 status codes 401/403/413/429/5xx) from redacted error
  bodies, without sending requests, retrying, or mutating host settings or transcripts.
---

# Claude API Error Triage Playbook

Owner agent: `ai-engineer`. Handoffs: provider/gateway defect → `software-engineer`; independent
evidence review → `quality-reviewer`; credential/proxy boundary → `security-review`; auth/SSO/MFA →
`claude-code-auth`.

## 1. Prerequisites & Inputs

1. **Error evidence (required):** API error body or rendered Claude Code error, HTTP status if
   available, `error.type`, and `request_id` if present. If absent, request once and stop (`BLOCKED`).
2. **Runtime metadata:** `claude --version`, provider/channel, model ID/alias, transport.
3. **Safe env metadata:** presence/names only of `ANTHROPIC_BETAS`,
   `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` (never read/print credential values).
4. **Session shape:** recent compaction/restart, parallel tool batch, voice/dictation input, and
   any external side-effecting operations in flight.

## 2. Admission Gate & Status Integrity

- `StopFailure.error = invalid_request` is **not** standalone proof of HTTP 400; record
  `status_evidence = INVALID_REQUEST_ONLY` until body/metadata confirms 400. Never default to 400.
- Route non-400 families out explicitly: `401`/`403` → `claude-code-auth`; `413` →
  `context-and-token-budget`; `429` → rate-limit / workspace-limit handling; `5xx` / transport →
  `systematic-debugging`.

## 3. Taxonomy (Categories A–F + UNKNOWN)

| ID | Category | Indicative signal |
|---|---|---|
| A | `beta_header_mismatch` | `anthropic-beta` + unsupported/unknown beta wording |
| B | `context_compaction_orphan` | `unexpected tool_use_id found in tool_result`, orphaned tool result after compaction/restore |
| C | `message_format` | `Unexpected role`, `messages.N` invalid, malformed voice/transcript or thinking block mismatch |
| D | `concurrent_tool_call` | tool use concurrency error, duplicate `tool_use` IDs, call/result order mismatch |
| E | `model_feature_compatibility` | unsupported assistant prefill, thinking mode/effort, or tool type/version |
| F | `spend_limit_reached` | explicit org/workspace API spend limit message with HTTP 400 evidence |
| — | `UNKNOWN` | insufficient evidence or ambiguous multi-rule match (valid outcome — never force A–F) |

## 4. Procedure

1. **Preserve first:** locate active Task ID and last valid Work Checkpoint; record redacted incident.
2. **Confirm status family:** classify `HTTP_400_CONFIRMED` / `INVALID_REQUEST_ONLY` / `UNKNOWN`.
3. **Normalize input:** handle non-natural-language input (UTF-8 replace, strip ANSI, NFKC,
   collapse whitespace, redact secrets) before matching.
4. **Run offline classifier:** `python -B <skill>/scripts/triage_400.py --stdin --json` (read-only,
   stdlib-only, emits **all** matching rules — no silent first-match tie-break).
5. **Manual confirmation:** verify literal signals, runtime version, and multi-matches (`ambiguous_with`).
6. **Recommend recovery path** (user-executed, never auto-retried):
   - A: single-session test (`env -u ANTHROPIC_BETAS CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1 claude`
     or PowerShell equivalent); note `=0` does NOT disable truthy flags.
   - B/C: prefer **Clean Resume** (new session loading Work Checkpoint) when transcript integrity is
     suspect; offer `/rewind` only when a clean turn boundary exists; do not use `/compact` to fix orphans.
   - D: mark uncertain external ops `UNKNOWN`; serialize tool calls on next session; check state before replay.
   - E: verify model/feature matrix; change only with user approval.
   - F: check console reset/policy; never auto-switch billing/workspace.
7. **Deliver** redacted Triage Report (`orion.claude-api-error-triage/2`) + unverified list.

## 5. Mandatory Gates & Safety Limits

- **G1 Evidence:** no triage from memory.
- **G2 Status integrity:** never default HTTP 400.
- **G3 Read-only:** classifier performs zero network I/O, subprocesses, file writes, or env changes.
- **G4 Checkpoint-first** before session/file recovery.
- **G5 Manual confirmation:** rule matches are advisory; `UNKNOWN`/ambiguity preserved.
- **G6 Secret hygiene:** redact API keys/bearer tokens/secrets; reject `.env*` paths (exit `4`).
- **G7 No auto-remediation / no retry loop:** user executes env/settings/billing changes personally.
- **G8 Operation idempotency:** never replay `UNKNOWN` external operations before checking target state.

## 6. Anti-Patterns

- Guessing HTTP 400 from `invalid_request` alone.
- Silent first-match classification when two rules fire (e.g., B and D).
- Printing raw unredacted error bodies containing tokens or editing `settings.json` / transcripts.
- Using `--fork-session` as Clean Resume from a suspect transcript.

## 7. Output Artifact

```text
# Claude API Error Triage — <incident-id>
HTTP status    : HTTP_400_CONFIRMED | INVALID_REQUEST_ONLY | UNKNOWN
Category       : A | B | C | D | E | F | UNKNOWN
Confidence     : HIGH | MEDIUM | LOW | UNKNOWN
Ambiguous with : <categories or none>
Matched rules  : <rule ids>
Redacted signal: <safe excerpt>
Recovery path  : RESUME | REWIND | CLEAN_RESUME | BLOCKED
Remediation    : <user-executable steps; NOT applied by agent>
```

## 8. Failure Handling

- Missing body → `BLOCKED` (request once).
- Primarily secret payload or `.env*` path → reject (exit `4`), ask for sanitized excerpt.
- Classifier missing/error → manual review using §3 taxonomy; report script unavailable.
