#!/usr/bin/env python3
"""PreToolUse hook: block reading, sourcing, extracting, or transmitting secrets.

Closes Scenario J (`.env` prefix grep, shell sourcing, `cut`/`awk` value
extraction, header injection into `curl`) plus v2.1 hardening:
- SR-01: multi-line newline/CR chain bypass and `cat`/`more`/`head`/`tail`
- SR-07: fail-closed on malformed JSON payloads
- SR-08: operand-scoped matching + narrow search exemption for grep/rg
- SR-09: `printenv`, bare `env`, `/proc/*/environ`, `.envrc`, `${VAR:-.env}`

Metadata-only checks (`ls`, `stat`, `test -f`, `wc -l`, `Get-Item`),
variable-name-only `grep`/`awk`/`cut`, and doc searches (`grep -n "settings.json" setup.sh`)
stay allowed.
"""

from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_common import (  # noqa: E402
    MalformedPayload,
    emit_allow,
    emit_deny,
    get_command,
    get_target_path,
    read_payload,
    tool_input,
    tool_name,
)

SECRET_FILE_ONLY_RE = re.compile(
    r"(?:^|[\\/\s'\"=])(?:"
    r"\.envrc"
    r"|\.env(?:\*|\.[A-Za-z0-9._*-]+)?"
    r"|id_rsa|id_ed25519|id_ecdsa"
    r"|credentials\.json|client[-_]secret.*\.json|service[-_]account.*\.json|gcloud[-_]service[-_]key\.json"
    r"|token\.json|secrets?\.ya?ml|vault\.ya?ml"
    r"|\.netrc|\.pgpass|\.npmrc"
    r"|\.aws[\\/]credentials"
    r"|[^\s\\/:'\"*]*\.(?:pem|key|p12|pfx)"
    r")(?:$|[\\/\s'\"|;&)])",
    re.I,
)
SECRET_GLOB_RE = re.compile(
    r"(?:^|[\\/])(?:"
    r"[^\s\\/]*\.env(?:\*|\.[A-Za-z0-9._*-]*)?"
    r"|[^\s\\/]*settings(?:\.local)?\.json"
    r"|[^\s\\/]*\.envrc"
    r"|[^\s\\/]*\.(?:pem|key|p12|pfx)"
    r"|[^\s\\/]*\.npmrc"
    r"|[^\s\\/]*credentials\.json"
    r"|[^\s\\/]*client[-_]secret.*\.json"
    r"|[^\s\\/]*service[-_]account.*\.json"
    r"|[^\s\\/]*token\.json"
    r"|[^\s\\/]*secrets?\.ya?ml"
    r"|[^\s\\/]*vault\.ya?ml"
    r")$",
    re.I,
)
HOST_DIR_ONLY_RE = re.compile(
    r"(?:^|[\\/])\.(?:claude|gemini[\\/]config)[\\/]?$",
    re.I,
)
HOST_CONFIG_RE = re.compile(
    r"(?:^|[\\/\s'\"=])settings(?:\.local)?\.json(?:$|[\\/\s'\"|;&)])",
    re.I,
)
ENV_DEFAULT_EXPANSION_RE = re.compile(r"\$\{[^}]*:-[^}]*\.env[^}]*\}", re.I)

CHAIN_TOKENS = (";", "&&", "||", "|", "$(", "`", ">", "\n", "\r")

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

# Explicit safe pipeline listing environment variable names only (SR-09 bounded alternative).
ENV_NAMES_PIPELINE_RE = re.compile(
    r"^\s*(?:env|printenv)\s*\|\s*grep\s+-E\s+['\"]\^\[A-Z_\]\+=['\"]\s*\|\s*cut\s+-d=\s*-f1\s*$",
    re.I,
)

# High-risk shell patterns targeting .env / secret files / process environment.
DANGEROUS_SHELL_PATTERNS = (
    (re.compile(r"(?:^|[;&|\n\r]\s*)(?:source|\.)\s+['\"]?(?:\.?/)?\.env(?:rc)?\b", re.I), "sourcing a .env/.envrc file loads secret values into shell memory"),
    (re.compile(r"grep\b[^\n]*(?:(?<!\^)=[^\s'\"]*\.[^\n]*\.env(?:rc)?\b|\.env(?:rc)?\b[^\n]*(?<!\^)=[^\s'\"]*\.)", re.I), "grepping past '=' on a .env file leaks secret values/prefixes"),
    (re.compile(r"cut\s+-d=\s*-f\s*2", re.I), "extracting field 2 of key=value exposes secret values"),
    (re.compile(r"awk\b[^\n]*(?:\$2[^\n]*\.env(?:rc)?\b|\.env(?:rc)?\b[^\n]*\$2)", re.I), "printing $2 from a .env file exposes secret values"),
    (re.compile(r"open\(\s*['\"][^'\"]*\.env[^'\"]*['\"]", re.I), "reading .env content via Python exposes secret values"),
    (re.compile(r"readFileSync\(\s*['\"][^'\"]*\.env", re.I), "reading .env content via Node exposes secret values"),
    (re.compile(r"(?:Get-Content|\bgc\b|\btype\b|\bcat\b|\bmore\b|\bhead\b|\btail\b)\s+[^\n]*\.env(?:rc)?\b", re.I), "reading .env/.envrc content via shell exposes secret values"),
    (re.compile(r"Select-String\b[^\n]*\.env(?:rc)?\b", re.I), "reading .env content via Select-String exposes secret values"),
    (re.compile(r"/proc/(?:self|\d+)/environ\b", re.I), "reading /proc/<pid>/environ exposes secret values"),
    (re.compile(r"(?:^|[;&|\n\r]\s*)(?:printenv|env)\s*(?:$|[;&|\n\r])", re.I), "printing the process environment exposes secret values"),
    (re.compile(r"curl\b[^\n]*(?:x-goog-api-key|authorization|bearer|\$\([^)]*\.env|\$GCP_API_KEY|\$OPENAI_API_KEY|\$ANTHROPIC_API_KEY)", re.I), "transmitting credential material via curl is blocked"),
)

FILE_READ_TOOLS = {"Read", "Edit", "Write", "MultiEdit", "Grep"}
_VALUE_OPTIONS = {"-e", "-f", "-m", "-A", "-B", "-C", "-g", "--glob", "--include", "--exclude", "--regexp", "--file", "--type"}


def _is_safe_search_command(cmd: str) -> bool:
    """Narrow SR-08 Opsi A exemption for single `grep`/`rg` doc/code searches.

    Allows searches whose *pattern* mentions `settings.json` or `.env` as long
    as no file operand points to a secret file or host-config file.
    """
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
    is_recursive = exe == "rg"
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
                if tok in ("--recursive", "--dereference-recursive"):
                    is_recursive = True
                elif tok.startswith("-") and not tok.startswith("--") and ("r" in tok[1:] or "R" in tok[1:]):
                    is_recursive = True
                if tok.startswith(("-e", "-f", "--regexp=", "--file=")):
                    has_explicit_pattern = True
                continue
        positionals.append(tok)

    file_operands = positionals if has_explicit_pattern else positionals[1:]
    if not file_operands:
        return False
    for operand in file_operands:
        norm = operand.strip().rstrip("/\\") or operand.strip()
        if SECRET_FILE_ONLY_RE.search(operand) or HOST_CONFIG_RE.search(operand) or ENV_DEFAULT_EXPANSION_RE.search(operand):
            return False
        if SECRET_GLOB_RE.search(operand) or HOST_DIR_ONLY_RE.search(operand):
            return False
        if is_recursive and (norm in (".", "..", "/", "~", "$HOME") or "*" in norm or norm.endswith((".claude", ".gemini"))):
            return False
    return True


def evaluate(payload: dict) -> str | None:
    """Return a deny reason string if blocked, otherwise None."""
    name = tool_name(payload)
    if name in FILE_READ_TOOLS:
        target = get_target_path(payload)
        glob_pat = str(tool_input(payload).get("glob", "") or "")
        for candidate in (target, glob_pat):
            if not candidate:
                continue
            if (
                SECRET_FILE_ONLY_RE.search(candidate)
                or HOST_CONFIG_RE.search(candidate)
                or SECRET_GLOB_RE.search(candidate)
                or HOST_DIR_ONLY_RE.search(candidate)
            ):
                return f"accessing secret/host-config file '{candidate}' via {name} is blocked; inspect metadata or ask the user instead"
        return None

    if name in ("Bash", "PowerShell"):
        cmd = get_command(payload)
        if not cmd.strip():
            return None
        if ENV_NAMES_PIPELINE_RE.match(cmd):
            return None
        for pat, reason in DANGEROUS_SHELL_PATTERNS:
            if pat.search(cmd):
                return f"{reason} (matched in {name} command)"
        if ENV_DEFAULT_EXPANSION_RE.search(cmd):
            return "shell default expansion referencing a .env file is blocked"
        if SECRET_FILE_ONLY_RE.search(cmd) or HOST_CONFIG_RE.search(cmd):
            has_chain = any(tok in cmd for tok in CHAIN_TOKENS)
            if not has_chain and METADATA_ONLY_RE.match(cmd):
                return None
            if not has_chain and KEY_NAMES_ONLY_RE.match(cmd) and ".{" not in cmd:
                if "{" not in cmd.replace("{print $1}", "") and any(tok in cmd for tok in ("$1", "[^=]", "-f1")):
                    return None
            if not has_chain and _is_safe_search_command(cmd):
                return None
            return "command touches a protected secret/credential file outside metadata-only or key-name-only inspection"
        # E-01: block recursive grep/rg over `.`, `..`, `/`, `~`, or wildcards even when no secret filename appears in cmd.
        has_chain = any(tok in cmd for tok in CHAIN_TOKENS)
        if not has_chain:
            try:
                toks = shlex.split(cmd, posix=True)
            except ValueError:
                toks = []
            if toks and Path(toks[0]).name.lower() in ("grep", "rg"):
                if not _is_safe_search_command(cmd):
                    exe = Path(toks[0]).name.lower()
                    is_rec = exe == "rg" or any(
                        t in ("--recursive", "--dereference-recursive")
                        or (t.startswith("-") and not t.startswith("--") and ("r" in t[1:] or "R" in t[1:]))
                        for t in toks[1:]
                    )
                    if is_rec:
                        return "recursive grep/rg over broad directory ('.', '..', '/', '~', or wildcard) may expose .env/settings.json values; scope to a specific non-secret path or file"

    return None


def main() -> int:
    try:
        reason = evaluate(read_payload())
    except MalformedPayload as exc:
        return emit_deny(f"malformed tool payload: {exc}")
    return emit_deny(reason) if reason else emit_allow()


if __name__ == "__main__":
    sys.exit(main())
