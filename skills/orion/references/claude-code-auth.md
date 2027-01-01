# Claude Code Session and Authentication Readiness

Use this protocol only when Claude Code authentication is missing, expired, misconfigured, or a tool operation requires a login that is not available.

## Readiness check

Check the CLI version and health when appropriate:

```bash
claude --version
claude doctor
claude auth status --text
```

Inside an active session, `/status` reports the active login method and account context. Do not inspect or print credential files.

## Interactive login

If login is required, ask the user to complete one of these official interactive flows:

```bash
claude auth login
```

Or, inside an existing Claude Code session:

```text
/login
```

The user must complete browser authorization and any SSO/MFA step. If the browser does not open, Claude Code may offer a URL to copy into the browser. Verify afterward with `claude auth status --text` or `/status`.

## Security controls

- Never request or accept passwords, API keys, OAuth tokens, browser codes, private keys, or recovery codes in chat.
- Never read, print, copy, stage, commit, or transmit `.credentials.json` or any other credential store.
- Never automate or bypass browser login, SSO, MFA, organization policy, or license requirements.
- Never run `/logout` or `claude auth logout` unless explicitly requested.
- Be aware that `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, cloud-provider credentials, or other configured methods can take precedence over a subscription login. Do not print their values; use `/status` to identify the active method.
- If authentication cannot be completed by the user, continue only with tasks that do not require the missing capability and clearly report the blocker.

## Troubleshooting

If an existing login is not being selected, check `/status`, the active credential method, and the official authentication precedence before proposing changes. Do not delete credentials or edit shell profiles automatically. If organization access is denied, the user may need an eligible plan, Console role, or administrator enablement.

Official documentation: https://code.claude.com/docs/en/authentication
