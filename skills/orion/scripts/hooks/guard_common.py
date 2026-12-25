#!/usr/bin/env python3
"""Shared helpers for ORION PreToolUse deterministic safety hooks.

Pure standard library. Reads a Claude Code PreToolUse JSON payload from stdin
and emits a deny decision JSON on stdout when a hard rule is violated.
"""

from __future__ import annotations

import json
import sys
from typing import Any


def read_payload() -> dict[str, Any]:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def tool_name(payload: dict[str, Any]) -> str:
    return str(payload.get("tool_name", "") or "")


def tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    ti = payload.get("tool_input")
    return ti if isinstance(ti, dict) else {}


def get_command(payload: dict[str, Any]) -> str:
    return str(tool_input(payload).get("command", "") or "")


def get_target_path(payload: dict[str, Any]) -> str:
    ti = tool_input(payload)
    for key in ("file_path", "path", "target_path", "notebook_path"):
        val = ti.get(key)
        if isinstance(val, str) and val:
            return val
    return ""


def emit_deny(reason: str) -> int:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"ORION Guard: {reason}",
                }
            }
        )
    )
    return 0


def emit_allow() -> int:
    return 0
