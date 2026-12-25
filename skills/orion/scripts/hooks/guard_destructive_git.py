#!/usr/bin/env python3
"""PreToolUse hook: block destructive or blanket Git commands.

Enforces ORION's Git lifecycle boundary deterministically (CT-05 &
references/git-lifecycle.md). Safe scoped commands like `git add app.py`,
`git status`, `git diff`, and normal `git push` remain allowed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_common import emit_allow, emit_deny, get_command, read_payload, tool_name  # noqa: E402

BLOCKED_GIT_PATTERNS = (
    (re.compile(r"\bgit\b[^\n;&|]*\bpush\b[^\n;&|]*(?:--force(?:-with-lease)?|\s-f\b)", re.I), "force-push is forbidden without explicit task-specific approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\breset\s+--hard\b", re.I), "`git reset --hard` is destructive and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\bclean\b[^\n;&|]*(?:-[a-zA-Z]*f[a-zA-Z]*|--force)", re.I), "`git clean -f` deletes untracked files and requires explicit user approval"),
    (re.compile(r"\bgit\b[^\n;&|]*\badd\s+(?:\.(?=\s|$|[;&|])|-A(?=\s|$|[;&|])|--all(?=\s|$|[;&|]))", re.I), "blanket staging (`git add .` / `-A` / `--all`) is forbidden; stage explicit paths"),
)


def evaluate(payload: dict) -> str | None:
    if tool_name(payload) not in ("Bash", "PowerShell"):
        return None
    cmd = get_command(payload)
    for pat, reason in BLOCKED_GIT_PATTERNS:
        if pat.search(cmd):
            return reason
    return None


def main() -> int:
    reason = evaluate(read_payload())
    return emit_deny(reason) if reason else emit_allow()


if __name__ == "__main__":
    sys.exit(main())
