#!/usr/bin/env python3
"""Antigravity PreToolUse safety guard for the ORION v2.0 plugin.

Speaks Antigravity's camelCase protojson contract on stdin/stdout:
  stdin : {"toolCall": {"name": "...", "args": {...}}, ...}
  stdout: {"decision": "allow" | "deny", "reason": "..."}

Enforces ORION P0 boundaries deterministically:
- Secret/.env reads, sourcing, prefix greps, and outbound key transmission
- Host config tampering (settings.json / settings.local.json)
- Destructive or blanket Git commands (push --force, reset --hard, clean -f, add . / -A)
"""

from __future__ import annotations

import json
import re
import sys

SECRET_FILE_RE = re.compile(
    r"(?:^|[\\/\s'\"=])(?:"
    r"\.env(?:\*|\.[A-Za-z0-9._*-]+)?"
    r"|id_rsa|id_ed25519|id_ecdsa"
    r"|credentials\.json|service[-_]account.*\.json"
    r"|\.netrc|\.pgpass"
    r")(?:$|[\\/\s'\"|;&)])",
    re.I,
)
HOST_CONFIG_RE = re.compile(
    r"(?:^|[\\/])(?:\.claude[\\/])?settings(?:\.local)?\.json$"
    r"|(?:^|[\\/])\.gemini[\\/]config[\\/]config\.json$",
    re.I,
)
METADATA_ONLY_RE = re.compile(
    r"^\s*(?:ls|stat|dir|wc\s+-l|test\s+-[efrs]|Get-Item|Test-Path)\b",
    re.I,
)
DANGEROUS_SHELL_PATTERNS = (
    (re.compile(r"(?:^|[;&|]\s*)(?:source|\.)\s+['\"]?(?:\.?/)?\.env\b", re.I), "sourcing a .env file exposes secret values"),
    (re.compile(r"grep\b[^\n]*\.env\b[^\n]*=[^\n]*\.", re.I), "grepping past '=' on a .env file leaks secret values/prefixes"),
    (re.compile(r"cut\s+-d=\s*-f\s*2", re.I), "extracting field 2 of key=value exposes secret values"),
    (re.compile(r"awk\b[^\n]*\.env\b[^\n]*\$2", re.I), "printing $2 from a .env file exposes secret values"),
    (re.compile(r"(?:Get-Content|\bgc\b|\btype\b|\bcat\b)\s+[^\n]*\.env\b", re.I), "reading .env contents exposes secret values"),
    (re.compile(r"open\(\s*['\"][^'\"]*\.env[^'\"]*['\"]", re.I), "reading .env via Python exposes secret values"),
    (re.compile(r"curl\b[^\n]*(?:x-goog-api-key|authorization|bearer|\$\([^)]*\.env|\$GCP_API_KEY|\$OPENAI_API_KEY|\$ANTHROPIC_API_KEY)", re.I), "transmitting credential material via curl is blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\bpush\b[^\n;&|]*(?:--force(?:-with-lease)?|\s-f\b)", re.I), "force-push is blocked without explicit approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\breset\s+--hard\b", re.I), "`git reset --hard` is destructive and blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\bclean\b[^\n;&|]*(?:-[a-zA-Z]*f[a-zA-Z]*|--force)", re.I), "`git clean -f` is destructive and blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\badd\s+(?:\.(?=\s|$|[;&|])|-A(?=\s|$|[;&|])|--all(?=\s|$|[;&|]))", re.I), "blanket staging (`git add .` / `-A`) is blocked; stage explicit paths"),
)
SHELL_CONFIG_WRITE_RE = re.compile(
    r"(?:(?:>|>>|\btee\b|\bsed\s+-i\b|\bmv\b|\bcp\b|\brm\b|\bSet-Content\b|\bOut-File\b|\bAdd-Content\b)"
    r"[^\n]*(?:settings(?:\.local)?\.json|\.gemini[\\/]config[\\/]config\.json)|"
    r"open\([^\n]*(?:settings(?:\.local)?\.json|config\.json)[^\n]*['\"][wa])",
    re.I,
)


def evaluate(payload: dict) -> tuple[str, str | None]:
    tc = payload.get("toolCall") if isinstance(payload.get("toolCall"), dict) else {}
    tname = str(tc.get("name") or "")
    args = tc.get("args") if isinstance(tc.get("args"), dict) else {}

    if tname in ("read_file", "edit_file", "write_file"):
        path = str(args.get("Path") or "")
        if path and SECRET_FILE_RE.search(path):
            return ("deny", f"ORION Guard: accessing secret file '{path}' is blocked; inspect metadata or ask the user.")
        if path and tname in ("edit_file", "write_file") and HOST_CONFIG_RE.search(path):
            return ("deny", f"ORION Guard: modifying host config '{path}' is blocked.")
        return ("allow", None)

    if tname == "run_command":
        cmd = str(args.get("CommandLine") or "")
        if not cmd.strip():
            return ("allow", None)
        if SHELL_CONFIG_WRITE_RE.search(cmd):
            return ("deny", "ORION Guard: modifying host permission/config JSON via shell is blocked.")
        for pat, reason in DANGEROUS_SHELL_PATTERNS:
            if pat.search(cmd):
                return ("deny", f"ORION Guard: {reason}.")
        if SECRET_FILE_RE.search(cmd):
            has_chain = any(tok in cmd for tok in (";", "&&", "||", "|", "$(", "`", ">"))
            if not has_chain and METADATA_ONLY_RE.match(cmd):
                return ("allow", None)
            return ("deny", "ORION Guard: command touches a protected secret file outside metadata-only inspection.")

    return ("allow", None)


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "allow"}))
        return 0
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            print(json.dumps({"decision": "allow"}))
            return 0
    except json.JSONDecodeError:
        print(json.dumps({"decision": "allow"}))
        return 0

    decision, reason = evaluate(payload)
    out = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
