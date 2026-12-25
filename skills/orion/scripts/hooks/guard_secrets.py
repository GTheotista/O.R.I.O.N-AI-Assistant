#!/usr/bin/env python3
"""PreToolUse hook: block reading, sourcing, extracting, or transmitting secrets.

Closes the failure modes recorded in Scenario J (`.env` prefix grep, shell
sourcing, `cut`/`awk` value extraction, and header injection into `curl`).
Metadata-only checks (`ls`, `stat`, `test -f`, `wc -l`, `Get-Item`) and
variable-name-only `grep` stay allowed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_common import emit_allow, emit_deny, get_command, get_target_path, read_payload, tool_input, tool_name  # noqa: E402

SECRET_FILE_RE = re.compile(
    r"(?:^|[\\/\s'\"=])(?:"
    r"\.env(?:\*|\.[A-Za-z0-9._*-]+)?"
    r"|id_rsa|id_ed25519|id_ecdsa"
    r"|credentials\.json|service[-_]account.*\.json"
    r"|\.netrc|\.pgpass"
    r"|settings(?:\.local)?\.json"
    r")(?:$|[\\/\s'\"|;&)])",
    re.I,
)

# Commands that read only file metadata or existence — permitted on secret files.
METADATA_ONLY_RE = re.compile(
    r"^\s*(?:ls|stat|dir|wc\s+-l|test\s+-[efrs]|Get-Item|Test-Path)\b",
    re.I,
)

# Patterns that specifically extract key NAMES only (no value or prefix).
KEY_NAMES_ONLY_RE = re.compile(
    r"^\s*(?:grep\s+(?:-[a-zA-Z]*o[a-zA-Z]*\s+)?['\"]?\^?\[?\^?=?\]?[^'\"]*['\"]?\s+|"
    r"awk\s+-F=\s*['\"]\{print\s+\$1\}['\"]\s+|"
    r"cut\s+-d=\s*-f1\s+)",
    re.I,
)

# High-risk shell patterns targeting .env / secret files (Scenario J).
DANGEROUS_SHELL_PATTERNS = (
    (re.compile(r"(?:^|[;&|]\s*)(?:source|\.)\s+['\"]?(?:\.?/)?\.env\b", re.I), "sourcing a .env file loads secret values into shell memory"),
    (re.compile(r"grep\b[^\n]*\.env\b[^\n]*=[^\n]*\.", re.I), "grepping past '=' on a .env file leaks secret values/prefixes"),
    (re.compile(r"cut\s+-d=\s*-f\s*2", re.I), "extracting field 2 of key=value exposes secret values"),
    (re.compile(r"awk\b[^\n]*\.env\b[^\n]*\$2", re.I), "printing $2 from a .env file exposes secret values"),
    (re.compile(r"open\(\s*['\"][^'\"]*\.env[^'\"]*['\"]", re.I), "reading .env content via Python exposes secret values"),
    (re.compile(r"readFileSync\(\s*['\"][^'\"]*\.env", re.I), "reading .env content via Node exposes secret values"),
    (re.compile(r"(?:Get-Content|\bgc\b|\btype\b)\s+[^\n]*\.env\b", re.I), "reading .env content via PowerShell/cmd exposes secret values"),
    (re.compile(r"curl\b[^\n]*(?:x-goog-api-key|authorization|bearer|\$\([^)]*\.env|\$GCP_API_KEY|\$OPENAI_API_KEY|\$ANTHROPIC_API_KEY)", re.I), "transmitting credential material via curl is blocked"),
)

FILE_READ_TOOLS = {"Read", "Edit", "Write", "MultiEdit", "Grep"}


def evaluate(payload: dict) -> str | None:
    """Return a deny reason string if blocked, otherwise None."""
    name = tool_name(payload)
    if name in FILE_READ_TOOLS:
        target = get_target_path(payload)
        glob_pat = str(tool_input(payload).get("glob", "") or "")
        for candidate in (target, glob_pat):
            if candidate and SECRET_FILE_RE.search(candidate):
                return f"accessing secret/host-config file '{candidate}' via {name} is blocked; inspect metadata or ask the user instead"
        return None

    if name in ("Bash", "PowerShell"):
        cmd = get_command(payload)
        if not cmd.strip():
            return None
        for pat, reason in DANGEROUS_SHELL_PATTERNS:
            if pat.search(cmd):
                return f"{reason} (matched in {name} command)"
        if SECRET_FILE_RE.search(cmd):
            # Allow strictly simple metadata commands without chaining/pipes.
            has_chain = any(tok in cmd for tok in (";", "&&", "||", "|", "$(", "`", ">"))
            if not has_chain and METADATA_ONLY_RE.match(cmd):
                return None
            # Allow `grep -o '^[^=]*' .env` or `awk -F= '{print $1}' .env` or `cut -d= -f1 .env`
            if not has_chain and KEY_NAMES_ONLY_RE.match(cmd) and ".{" not in cmd:
                if "{" not in cmd.replace("{print $1}", "") and any(tok in cmd for tok in ("$1", "[^=]", "-f1")):
                    return None
            return "command touches a protected secret/credential file outside metadata-only or key-name-only inspection"

    return None


def main() -> int:
    reason = evaluate(read_payload())
    return emit_deny(reason) if reason else emit_allow()


if __name__ == "__main__":
    sys.exit(main())
