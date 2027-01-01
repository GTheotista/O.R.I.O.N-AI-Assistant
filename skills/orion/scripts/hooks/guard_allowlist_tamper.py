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
PROTECTED_CONFIG_MENTION_RE = re.compile(
    r"settings(?:\.local)?\.json",
    re.I,
)
# E-03: predicate approach — if a command references settings(.local).json AND
# carries any write, in-place-edit, copy, move, delete, symlink, or write-API
# indicator, deny regardless of the specific tool name.
SHELL_WRITE_INDICATOR_RE = re.compile(
    r"(?:>>?|\btee\b|\bdd\b|\binstall\b|\brsync\b|\btruncate\b|\bshred\b"
    r"|\bmv\b|\bcp\b|\brm\b|\bln\b|\bchmod\b|\bchown\b"
    r"|\bsed\b[^\n]*(?:\s-[a-zA-Z]*i|--in-place)"
    r"|\bperl\b[^\n]*(?:\s-[a-zA-Z]*i|\binplace)"
    r"|\bruby\b[^\n]*(?:\s-[a-zA-Z]*i|\binplace)"
    r"|\bSet-Content\b|\bOut-File\b|\bAdd-Content\b|\bMove-Item\b|\bCopy-Item\b|\bRemove-Item\b|\bNew-Item\b"
    r"|\bopen\([^)]*['\"][rwa+b]*[wa+][rwa+b]*['\"]"
    r"|\bwrite_text\b|\bwrite_bytes\b|\bwriteFileSync\b|\bwriteFile\b"
    r"|\bos\.(?:replace|rename|remove|unlink|symlink)\b"
    r"|\bshutil\.(?:copy|copy2|copyfile|move|rmtree)\b"
    r"|\bfs\.(?:write|rename|copyFile|unlink|symlink)\b"
    r"|\.unlink\s*\()",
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
        if PROTECTED_CONFIG_MENTION_RE.search(cmd) and SHELL_WRITE_INDICATOR_RE.search(cmd):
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
