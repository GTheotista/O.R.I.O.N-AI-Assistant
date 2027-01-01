# Manual Guard-Parity Patch Plan — Audit `AUD-01` & `AUD-10` (v3.0.1)

> **Why manual?** Active `PreToolUse` self-tamper protection in `integrations/antigravity/scripts/orion_ag_guard.py` intentionally blocks agents from editing `skills/orion/scripts/hooks/*.py`, `integrations/antigravity/scripts/orion_ag_guard.py`, or `plugins/orion/hooks.json`. Per ORION's hard safety rule, the agent did **not** bypass or disable the guard. Apply these surgical edits personally (then regenerate pinned manifests and run `verify-release.py`).

## 1. `skills/orion/scripts/hooks/guard_secrets.py` (`AUD-01`)

Add the missing Antigravity v2 rules to `DANGEROUS_SHELL_PATTERNS`:

```python
(re.compile(r"(?:Path|PurePath)\(\s*['\"][^'\"]*\.env(?!\.(?:example|sample|template|dist)['\"])[^'\"]*['\"][^)]*\)\s*\.\s*read_(?:text|bytes)\b", re.I), "reading .env via pathlib exposes secret values"),
(re.compile(r"readFile(?:Sync)?\(\s*['\"][^'\"]*\.env(?!\.(?:example|sample|template|dist)['\"])", re.I), "reading .env via Node exposes secret values"),
(re.compile(r"['\"]\.['\"]\s*\+\s*['\"]env(?:rc)?['\"]|['\"]\.e['\"]\s*\+\s*['\"]nv", re.I), "obfuscated .env filename concatenation is blocked"),
(re.compile(r"(?:print|pprint|json\.dumps)\s*\([^)]*\bos\.environ\b(?!\s*\.get\(\s*['\"]PATH['\"])", re.I), "dumping process environment via Python exposes secret values"),
(re.compile(r"(?:console\.log|JSON\.stringify)\s*\([^)]*\bprocess\.env\b(?!\.)", re.I), "dumping process environment via Node exposes secret values"),
(re.compile(r"\b(?:Get-ChildItem|gci|dir|ls)\s+(?:-Path\s+|-LiteralPath\s+)?['\"]?env:", re.I), "dumping PowerShell Env: drive exposes secret values"),
(re.compile(r"\[(?:System\.)?Environment\]::GetEnvironmentVariables\b", re.I), "calling Environment.GetEnvironmentVariables exposes secret values"),
(re.compile(r"\bcmd(?:\.exe)?\s+/c\s+['\"]?\s*set\s*['\"]?\s*(?:$|[;&|\n\r])", re.I), "printing cmd environment exposes secret values"),
```

## 2. `skills/orion/scripts/hooks/guard_allowlist_tamper.py` (`AUD-01`)

Extend `PROTECTED_CONFIG_RE` and `PROTECTED_CONFIG_MENTION_RE` to block write/tamper attempts against ORION's own hook/guard files (while keeping reads allowed for auditing):

```python
PROTECTED_CONFIG_RE = re.compile(
    r"(?:^|[\\/])(?:\.claude[\\/])?settings(?:\.local)?\.json$"
    r"|plugins[\\/]orion[\\/]hooks\.json$"
    r"|orion_ag_guard\.py$"
    r"|skills[\\/]orion[\\/]scripts[\\/]hooks[\\/][^\\/]+\.py$",
    re.I,
)
PROTECTED_CONFIG_MENTION_RE = re.compile(
    r"settings(?:\.local)?\.json"
    r"|plugins[\\/]orion[\\/]hooks\.json"
    r"|orion_ag_guard\.py"
    r"|skills[\\/]orion[\\/]scripts[\\/]hooks[\\/][^\\/\s'\"]+\.py",
    re.I,
)
```

## 3. `skills/orion/scripts/hooks/guard_destructive_git.py` (`AUD-01`)

Extend `stash drop` pattern to cover `stash clear`:

```python
(re.compile(r"\bgit\b[^\n]*\bstash\s+(?:drop|clear)\b", re.I), "`git stash drop/clear` destroys stashed work and requires explicit user approval"),
```

## 4. `integrations/antigravity/scripts/orion_ag_guard.py` (`AUD-10`)

Handle escaped quotes inside `git commit -m "..."` messages:

```python
GIT_COMMIT_MSG_RE = re.compile(
    r"(\bgit\b[^\n]*\bcommit\b[^\n]*?)(?:\s+-m\s+|\s+--message(?:=|\s+))(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')",
    re.I,
)
```

## 5. Post-Patch Verification (Run Personally)

1. Add matching deny/allow vectors to `tests/vectors/{secrets,allowlist_tamper,destructive_git,antigravity}.json`.
2. Regenerate both pinned manifests (requires second-reviewer sign-off per `.github/CODEOWNERS`):
   ```powershell
   python -B skills/orion/scripts/verify-release.py --write-hooks-manifest --write-distribution-manifest
   ```
3. Run release gate & reinstall:
   ```powershell
   python -B skills/orion/scripts/verify-release.py
   powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1 -Scope global -Target claude,antigravity,gemini -NoUpdate
   ```
