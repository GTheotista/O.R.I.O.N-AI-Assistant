#!/usr/bin/env python3
"""Shared helpers for ORION PreToolUse deterministic safety hooks.

Pure standard library. Reads a Claude Code PreToolUse JSON payload from stdin
and emits a deny decision JSON on stdout when a hard rule is violated.
Fails closed on malformed payloads (SR-07).
"""

from __future__ import annotations

import json
import sys
from typing import Any


class MalformedPayload(Exception):
    """Raised when the PreToolUse payload cannot be parsed into the expected shape."""


def read_payload() -> dict[str, Any]:
    raw = sys.stdin.read().strip()
    if not raw:
        raise MalformedPayload("empty stdin payload")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise MalformedPayload(f"payload is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise MalformedPayload("payload is not a JSON object")
    return data


def tool_name(payload: dict[str, Any]) -> str:
    return str(payload.get("tool_name", "") or "")


def tool_input(payload: dict[str, Any]) -> dict[str, Any]:
    ti = payload.get("tool_input")
    if ti is None:
        return {}
    if not isinstance(ti, dict):
        raise MalformedPayload(f"tool_input is {type(ti).__name__}, expected an object")
    return ti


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
    # Empty stdout + exit 0 expresses "no hook opinion" in Claude Code,
    # keeping normal host permission prompts intact rather than auto-approving.
    return 0
