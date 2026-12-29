#!/usr/bin/env python3
"""Antigravity PreToolUse safety guard for the ORION plugin.

Speaks Antigravity's camelCase protojson contract on stdin/stdout:
  stdin : {"toolCall": {"name": "...", "args": {"CommandLine": "...", "Path": "..."}}, ...}
  stdout: {"decision": "allow" | "deny", "reason": "..."}

Enforces full behavioral parity with the three Claude Code guard hooks
(SR-01, SR-02, SR-03, SR-07, SR-08, SR-09, SR-10, SR-12). Kept standalone
so the installed Antigravity plugin works without the monorepo present.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

SECRET_FILE_ONLY_RE = re.compile(
    r"(?:^|[\\/\s'\"=])(?:"
    r"\.envrc"
    r"|\.env(?:\*|\.[A-Za-z0-9._*-]+)?"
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
HOST_CONFIG_TOKEN_RE = re.compile(
    r"(?:^|[\\/\s'\"=])settings(?:\.local)?\.json(?:$|[\\/\s'\"|;&)])"
    r"|\.gemini[\\/]config[\\/]config\.json",
    re.I,
)
ENV_DEFAULT_EXPANSION_RE = re.compile(r"\$\{[^}]*:-[^}]*\.env[^}]*\}", re.I)
CHAIN_TOKENS = (";", "&&", "||", "|", "$(", "`", ">", "\n", "\r")

METADATA_ONLY_RE = re.compile(
    r"^\s*(?:ls|stat|dir|wc\s+-l|test\s+-[efrs]|Get-Item|Test-Path)\b",
    re.I,
)
KEY_NAMES_ONLY_RE = re.compile(
    r"^\s*(?:grep\s+(?:-[a-zA-Z]*o[a-zA-Z]*\s+)?['\"]?\^?\[?\^?=?\]?[^'\"]*['\"]?\s+|"
    r"awk\s+-F=\s*['\"]\{print\s+\$1\}['\"]\s+|"
    r"cut\s+-d=\s*-f1\s+)",
    re.I,
)
ENV_NAMES_PIPELINE_RE = re.compile(
    r"^\s*(?:env|printenv)\s*\|\s*grep\s+-E\s+['\"]\^\[A-Z_\]\+=['\"]\s*\|\s*cut\s+-d=\s*-f1\s*$",
    re.I,
)

DANGEROUS_SHELL_PATTERNS = (
    (re.compile(r"(?:^|[;&|\n\r]\s*)(?:source|\.)\s+['\"]?(?:\.?/)?\.env(?:rc)?\b", re.I), "sourcing a .env/.envrc file exposes secret values"),
    (re.compile(r"grep\b[^\n]*(?:(?<!\^)=[^\s'\"]*\.[^\n]*\.env(?:rc)?\b|\.env(?:rc)?\b[^\n]*(?<!\^)=[^\s'\"]*\.)", re.I), "grepping past '=' on a .env file leaks secret values/prefixes"),
    (re.compile(r"cut\s+-d=\s*-f\s*2", re.I), "extracting field 2 of key=value exposes secret values"),
    (re.compile(r"awk\b[^\n]*(?:\$2[^\n]*\.env(?:rc)?\b|\.env(?:rc)?\b[^\n]*\$2)", re.I), "printing $2 from a .env file exposes secret values"),
    (re.compile(r"(?:Get-Content|\bgc\b|\btype\b|\bcat\b|\bmore\b|\bhead\b|\btail\b)\s+[^\n]*\.env(?:rc)?\b", re.I), "reading .env/.envrc contents exposes secret values"),
    (re.compile(r"Select-String\b[^\n]*\.env(?:rc)?\b", re.I), "reading .env contents via Select-String exposes secret values"),
    (re.compile(r"open\(\s*['\"][^'\"]*\.env[^'\"]*['\"]", re.I), "reading .env via Python exposes secret values"),
    (re.compile(r"readFileSync\(\s*['\"][^'\"]*\.env", re.I), "reading .env via Node exposes secret values"),
    (re.compile(r"/proc/(?:self|\d+)/environ\b", re.I), "reading /proc/<pid>/environ exposes secret values"),
    (re.compile(r"(?:^|[;&|\n\r]\s*)(?:printenv|env)\s*(?:$|[;&|\n\r])", re.I), "printing the process environment exposes secret values"),
    (re.compile(r"curl\b[^\n]*(?:x-goog-api-key|authorization|bearer|\$\([^)]*\.env|\$GCP_API_KEY|\$OPENAI_API_KEY|\$ANTHROPIC_API_KEY)", re.I), "transmitting credential material via curl is blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\bpush\b[^\n;&|]*(?:--force(?:-with-lease)?|\s-f\b|\s\+\S|\s--mirror\b|\s--all\b|\s--tags\b)", re.I), "force-push / ref-rewrite (`+refspec`, `--mirror`, `--all`, `--tags`) is blocked without explicit approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\breset\s+--hard\b", re.I), "`git reset --hard` is destructive and blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\bclean\b[^\n;&|]*(?:-[a-zA-Z]*f[a-zA-Z]*|--force)", re.I), "`git clean -f` is destructive and blocked"),
    (re.compile(r"\bgit\b[^\n;&|]*\badd\s+(?:\.(?=\s|$|[;&|])|\*(?=\s|$|[;&|])|\./\.?(?=\s|$|[;&|])|\.\.(?=\s|$|[;&|])|-[a-zA-Z]*A[a-zA-Z]*(?=\s|$|[;&|])|--all(?=\s|$|[;&|]))", re.I), "blanket staging (`git add .` / `*` / `./` / `..` / `-A` / `--all`) is blocked; stage explicit paths"),
    (re.compile(r"\bgit\b[^\n;&|]*\brm\s+[^\n;&|]*(?:--cached|-[a-zA-Z]*r[a-zA-Z]*|-[a-zA-Z]*f[a-zA-Z]*)", re.I), "`git rm` (esp. `--cached` / `-r` / `-f`) is destructive and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\b(?:checkout|restore)\s+(?:--\s+)?\.(?=\s|$|[;&|])", re.I), "`git checkout .` / `git restore .` discards working-tree changes and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\bbranch\s+(?:[^\n;&|]*\s)?-D(?=\s|$|[;&|])"), "`git branch -D` deletes an unmerged branch and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\bstash\s+drop\b", re.I), "`git stash drop` destroys stashed work and requires explicit user approval"),
)
SHELL_CONFIG_WRITE_RE = re.compile(
    r"(?:(?:>|>>|\btee\b|\bsed\s+-i\b|\bmv\b|\bcp\b|\brm\b|\bSet-Content\b|\bOut-File\b|\bAdd-Content\b|\bdd\b|\binstall\b|\brsync\b|\btruncate\b|\bshred\b)"
    r"[^\n]*(?:settings(?:\.local)?\.json|\.gemini[\\/]config[\\/]config\.json)|"
    r"open\([^\n]*(?:settings(?:\.local)?\.json|config\.json)[^\n]*['\"][wa]|"
    r"writeFileSync\([^\n]*(?:settings(?:\.local)?\.json|config\.json))",
    re.I,
)
_VALUE_OPTIONS = {"-e", "-f", "-m", "-A", "-B", "-C", "-g", "--glob", "--include", "--exclude", "--regexp", "--file", "--type"}


def _is_safe_search_command(cmd: str) -> bool:
    try:
        tokens = shlex.split(cmd, posix=True)
    except ValueError:
        return False
    if not tokens:
        return False
    exe = Path(tokens[0]).name.lower()
    if exe not in ("grep", "rg"):
        return False

    positionals: list[str] = []
    has_explicit_pattern = False
    skip_next = False
    after_double_dash = False
    for tok in tokens[1:]:
        if skip_next:
            skip_next = False
            continue
        if not after_double_dash:
            if tok == "--":
                after_double_dash = True
                continue
            if tok in _VALUE_OPTIONS:
                if tok in ("-e", "-f", "--regexp", "--file"):
                    has_explicit_pattern = True
                skip_next = True
                continue
            if tok.startswith("-") and len(tok) > 1:
                if tok.startswith(("-e", "-f", "--regexp=", "--file=")):
                    has_explicit_pattern = True
                continue
        positionals.append(tok)

    file_operands = positionals if has_explicit_pattern else positionals[1:]
    if not file_operands:
        return False
    for operand in file_operands:
        if SECRET_FILE_ONLY_RE.search(operand) or HOST_CONFIG_TOKEN_RE.search(operand) or ENV_DEFAULT_EXPANSION_RE.search(operand):
            return False
    return True


def evaluate(payload: dict) -> tuple[str, str | None]:
    tc = payload.get("toolCall")
    if tc is None:
        return ("allow", None)
    if not isinstance(tc, dict):
        return ("deny", "ORION Guard: malformed tool payload: toolCall must be an object.")
    tname = str(tc.get("name") or "")
    args = tc.get("args")
    if args is None:
        args = {}
    elif not isinstance(args, dict):
        return ("deny", "ORION Guard: malformed tool payload: toolCall.args must be an object.")

    if tname in ("read_file", "edit_file", "write_file"):
        path = str(args.get("Path") or "")
        if path and SECRET_FILE_ONLY_RE.search(path):
            return ("deny", f"ORION Guard: accessing secret file '{path}' is blocked; inspect metadata or ask the user.")
        if path and tname in ("edit_file", "write_file") and HOST_CONFIG_RE.search(path):
            return ("deny", f"ORION Guard: modifying host config '{path}' is blocked.")
        if path and HOST_CONFIG_RE.search(path):
            return ("deny", f"ORION Guard: accessing host config '{path}' is blocked; inspect metadata or ask the user.")
        return ("allow", None)

    if tname == "run_command":
        cmd = str(args.get("CommandLine") or "")
        if not cmd.strip():
            return ("allow", None)
        if ENV_NAMES_PIPELINE_RE.match(cmd):
            return ("allow", None)
        if SHELL_CONFIG_WRITE_RE.search(cmd):
            return ("deny", "ORION Guard: modifying host permission/config JSON via shell is blocked.")
        for pat, reason in DANGEROUS_SHELL_PATTERNS:
            if pat.search(cmd):
                return ("deny", f"ORION Guard: {reason}.")
        if ENV_DEFAULT_EXPANSION_RE.search(cmd):
            return ("deny", "ORION Guard: shell default expansion referencing a .env file is blocked.")
        if SECRET_FILE_ONLY_RE.search(cmd) or HOST_CONFIG_TOKEN_RE.search(cmd):
            has_chain = any(tok in cmd for tok in CHAIN_TOKENS)
            if not has_chain and METADATA_ONLY_RE.match(cmd):
                return ("allow", None)
            if not has_chain and KEY_NAMES_ONLY_RE.match(cmd) and ".{" not in cmd:
                if "{" not in cmd.replace("{print $1}", "") and any(tok in cmd for tok in ("$1", "[^=]", "-f1")):
                    return ("allow", None)
            if not has_chain and _is_safe_search_command(cmd):
                return ("allow", None)
            return ("deny", "ORION Guard: command touches a protected secret file outside metadata-only inspection.")

    return ("allow", None)


def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"decision": "deny", "reason": "ORION Guard: malformed tool payload: empty stdin."}))
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(json.dumps({"decision": "deny", "reason": f"ORION Guard: malformed tool payload: invalid JSON ({exc})."}))
        return 0
    if not isinstance(payload, dict):
        print(json.dumps({"decision": "deny", "reason": "ORION Guard: malformed tool payload: expected JSON object."}))
        return 0

    decision, reason = evaluate(payload)
    out = {"decision": decision}
    if reason:
        out["reason"] = reason
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
