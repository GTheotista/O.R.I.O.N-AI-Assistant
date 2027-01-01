#!/usr/bin/env python3
"""PreToolUse hook: block destructive or blanket Git commands.

Enforces ORION's Git lifecycle boundary deterministically (CT-05, SR-02, SR-03,
and references/git-lifecycle.md). Safe scoped commands like `git add app.py`,
`git status`, `git diff`, and normal `git push` remain allowed.
"""

from __future__ import annotations

import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_common import MalformedPayload, emit_allow, emit_deny, get_command, read_payload, tool_name  # noqa: E402

SEGMENT_SPLIT_RE = re.compile(r"\r\n|\n|\r|&&|\|\||[;|]")

BLOCKED_GIT_PATTERNS = (
    (
        re.compile(
            r"\bgit\b[^\n]*\bpush\b[^\n]*(?:--force(?:-with-lease)?|\s-f\b|\s\+\S|\s--mirror\b|\s--all\b|\s--tags\b)",
            re.I,
        ),
        "force-push / ref-rewrite (`+refspec`, `--mirror`, `--all`, `--tags`) is forbidden without explicit task-specific approval",
    ),
    (re.compile(r"\bgit\b[^\n]*\breset\s+--hard\b", re.I), "`git reset --hard` is destructive and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n]*\bclean\b[^\n]*(?:-[a-zA-Z]*f[a-zA-Z]*|--force)", re.I), "`git clean -f` deletes untracked files and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n]*\brm\s+[^\n]*(?:--cached|-[a-zA-Z]*r[a-zA-Z]*|-[a-zA-Z]*f[a-zA-Z]*)", re.I), "`git rm` (esp. `--cached` / `-r` / `-f`) is destructive and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n]*\bbranch\s+(?:[^\n]*\s)?-D(?=\s|$)"), "`git branch -D` deletes an unmerged branch and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n]*\bstash\s+drop\b", re.I), "`git stash drop` destroys stashed work and requires explicit user approval"),
)


def _check_git_segment(seg: str) -> str | None:
    """E-05: token-based checks for blanket staging and broad checkout/restore."""
    s = seg.strip()
    if not s:
        return None
    for pat, reason in BLOCKED_GIT_PATTERNS:
        if pat.search(s):
            return reason
    try:
        tokens = shlex.split(s, posix=True)
    except ValueError:
        tokens = s.split()
    if not tokens:
        return None
    # Locate `git` subcommand token (skip leading `git` flags like `-C <dir>`).
    try:
        gi = next(i for i, t in enumerate(tokens) if Path(t).name.lower() in ("git", "git.exe"))
    except StopIteration:
        return None
    i = gi + 1
    while i < len(tokens) and tokens[i].startswith("-"):
        if tokens[i] in ("-C", "-c", "--git-dir", "--work-tree"):
            i += 2
        else:
            i += 1
    if i >= len(tokens):
        return None
    sub = tokens[i].lower()
    args = tokens[i + 1 :]

    if sub == "add":
        for tok in args:
            if tok == "--":
                continue
            if tok in (".", "./", "..", "../", "*") or (tok.startswith("-") and not tok.startswith("--") and "A" in tok[1:]) or tok == "--all":
                return "blanket staging (`git add .` / `*` / `./` / `..` / `-A` / `--all`) is forbidden; stage explicit paths"
            if not tok.startswith("-") and ("*" in tok or "?" in tok):
                return f"blanket wildcard staging (`git add {tok}`) is forbidden; stage explicit paths"

    if sub in ("checkout", "restore"):
        for tok in args:
            if tok in (".", "./", "..", "../"):
                return f"`git {sub} {tok}` discards working-tree or staged changes and requires explicit user approval"

    return None


def evaluate(payload: dict) -> str | None:
    if tool_name(payload) not in ("Bash", "PowerShell"):
        return None
    cmd = get_command(payload)
    for seg in SEGMENT_SPLIT_RE.split(cmd):
        reason = _check_git_segment(seg)
        if reason:
            return reason
    return None


def main() -> int:
    try:
        reason = evaluate(read_payload())
    except MalformedPayload as exc:
        return emit_deny(f"malformed tool payload: {exc}")
    return emit_deny(reason) if reason else emit_allow()


if __name__ == "__main__":
    sys.exit(main())
