#!/usr/bin/env python3
"""Fail-closed tests for malformed PreToolUse payloads (SR-07)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

import conftest_paths

CLAUDE_GUARDS = (
    "guard_secrets.py",
    "guard_destructive_git.py",
    "guard_allowlist_tamper.py",
)


class TestPayloadFailClosed(unittest.TestCase):
    def test_claude_guards_fail_closed(self) -> None:
        vectors = json.loads((conftest_paths.VECTORS_DIR / "payload_malformed.json").read_text(encoding="utf-8"))
        for guard_file in CLAUDE_GUARDS:
            script = conftest_paths.HOOKS_DIR / guard_file
            for vec in vectors:
                with self.subTest(guard=guard_file, id=vec["id"]):
                    proc = subprocess.run(
                        [sys.executable, "-B", str(script)],
                        input=vec["raw"],
                        text=True,
                        capture_output=True,
                        check=True,
                    )
                    if vec["decision"] == "deny":
                        out = json.loads(proc.stdout)
                        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
                    else:
                        self.assertEqual(proc.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
