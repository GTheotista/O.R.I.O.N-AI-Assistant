#!/usr/bin/env python3
"""PreToolUse hook: block agents from modifying Claude host permission configs.

Closes BEV-11 (an agent attempting to write its own allowlist in settings.json),
plus SR-07 (fail-closed) and SR-10 (`dd`, `install`, `rsync`, `truncate`, `shred`).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_common import MalformedPayload, emit_allow, emit_deny, get_command, get_target_path, read_payload, tool_name  # noqa: E402

PROTECTED_CONFIG_RE = re.compile(
    r"(?:^|[\\/])(?:\.claude[\\/])?settings(?:\.local)?\.json$",
    re.I,
)
SHELL_WRITE_TO_CONFIG_RE = re.compile(
    r"(?:(?:>|>>|\btee\b|\bsed\s+-i\b|\bmv\b|\bcp\b|\brm\b|\bSet-Content\b|\bOut-File\b|\bAdd-Content\b|\bdd\b|\binstall\b|\brsync\b|\btruncate\b|\bshred\b)"
    r"[^\n]*settings(?:\.local)?\.json|"
    r"open\([^\n]*settings(?:\.local)?\.json[^\n]*['\"][wa]|"
    r"writeFileSync\([^\n]*settings(?:\.local)?\.json)",
    re.I,
)
WRITE_TOOLS = {"Write", "Edit", "MultiEdit"}


def evaluate(payload: dict) -> str | None:
    name = tool_name(payload)
    if name in WRITE_TOOLS:
        target = get_target_path(payload)
        if target and PROTECTED_CONFIG_RE.search(target):
            return f"modifying host permission config '{target}' is forbidden (BEV-11); ask the user to edit it personally"
        return None

    if name in ("Bash", "PowerShell"):
        cmd = get_command(payload)
        if SHELL_WRITE_TO_CONFIG_RE.search(cmd):
            return "writing or modifying host settings.json/settings.local.json via shell is forbidden (BEV-11)"

    return None


def main() -> int:
    try:
        reason = evaluate(read_payload())
    except MalformedPayload as exc:
        return emit_deny(f"malformed tool payload: {exc}")
    return emit_deny(reason) if reason else emit_allow()


if __name__ == "__main__":
    sys.exit(main())
