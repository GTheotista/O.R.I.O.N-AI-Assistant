---
name: claude-code-auth
description: Use when Claude Code login, subscription authentication, SSO, MFA, or credential state blocks a task; diagnose safely and guide user-operated login.
---

# Claude Code Authentication Readiness

Owner agent: `software-engineer` (diagnosis only; user performs interactive login/SSO/MFA).

## 1. Separate Credential Domains

Claude Code login does **not** automatically authenticate Git, MCP servers, or cloud CLIs. Identify which domain is actually blocking the task:

| Domain | Safe Status Check (no secret values) | User-Operated Login |
|---|---|---|
| Claude Code account | `claude auth status --text` (if supported) or `/status` inside session | `claude auth login` or `/login` |
| Git remote | `git ls-remote --heads origin` (never print credential-bearing URLs) | OS credential helper / SSH agent / user token prompt |
| Cloud CLI (e.g., GCP/AWS) | `gcloud auth list` (account names only) / `aws sts get-caller-identity` | `gcloud auth login` / `aws sso login` |
| MCP / API keys | Check variable **name** exists only (never echo value) | Host secret manager or user env config |

## 2. Safe Diagnosis Procedure

1. Identify the exact blocked command and credential domain (distinguish **auth failure** from **network/DNS/429 quota** or **host permission denial**).
2. Run only read-only, non-secret status checks; if the CLI does not recognize a subcommand, inspect `<cli> --help` instead of guessing.
3. On Windows PowerShell vs Git Bash/POSIX, note that login state in one shell/profile does not always reflect another environment's `ENV` variables or PATH.
4. Instruct the user to complete interactive login, browser OAuth, SSO, or MFA **personally**.
5. Re-run the safe status check after the user finishes. Do not claim authentication works before an observed authenticated result.

## 3. Hard Safety Rules

- Never request, print, read, persist, copy, or transmit passwords, API keys, OAuth tokens, browser codes, cookies, `.env*` values, or credential-store files.
- If a host permission layer denies the status command, stop immediately, report `BLOCKED`, and never wrap/retry it.

## Anti-Patterns

- Asking users to paste passwords, OAuth tokens, cookies, or `.env*` values into chat.
- Confusing Claude Code login state with Git, cloud CLI, or MCP credential state.
- Claiming authentication succeeded before observing a fresh safe status check.
- Wrapping or retrying host-denied status checks instead of reporting `BLOCKED`.

## Output Artifact

```text
Domain     : Claude Code | Git | Cloud CLI | MCP/API key
Status     : AUTHENTICATED | NOT AUTHENTICATED | BLOCKED | UNKNOWN
Evidence   : <observed safe status output — zero secret values>
User Step  : <exact interactive login/SSO/MFA command for user>
Re-verify  : <safe status command to run after login>
```
