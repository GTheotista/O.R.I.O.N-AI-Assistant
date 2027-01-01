#!/usr/bin/env python3
"""Vector-driven tests for guard_secrets.py (Scenario J, SR-01, SR-08, SR-09)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

import conftest_paths
import guard_secrets


class TestGuardSecrets(unittest.TestCase):
    def test_vectors(self) -> None:
        vectors = json.loads((conftest_paths.VECTORS_DIR / "secrets.json").read_text(encoding="utf-8"))
        for vec in vectors:
            payload = {"tool_name": vec["tool"], "tool_input": vec["input"]}
            with self.subTest(id=vec["id"], name=vec["name"]):
                reason = guard_secrets.evaluate(payload)
                if vec["decision"] == "deny":
                    self.assertIsNotNone(reason, f"Expected deny for {vec['id']} ({vec['input']})")
                    if vec.get("reason_contains"):
                        self.assertIn(vec["reason_contains"].lower(), reason.lower())
                else:
                    self.assertIsNone(reason, f"Expected allow for {vec['id']} ({vec['input']}), got: {reason}")

    def test_cli_json_deny_output(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-B", str(conftest_paths.HOOKS_DIR / "guard_secrets.py")],
            input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "cat .env"}}),
            text=True,
            capture_output=True,
            check=True,
        )
        out = json.loads(proc.stdout)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("ORION Guard:", out["hookSpecificOutput"]["permissionDecisionReason"])


if __name__ == "__main__":
    unittest.main()
