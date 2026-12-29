#!/usr/bin/env python3
"""Vector-driven tests for guard_destructive_git.py (CT-05, SR-02, SR-03)."""

from __future__ import annotations

import json
import unittest

import conftest_paths
import guard_destructive_git


class TestGuardDestructiveGit(unittest.TestCase):
    def test_vectors(self) -> None:
        vectors = json.loads((conftest_paths.VECTORS_DIR / "destructive_git.json").read_text(encoding="utf-8"))
        for vec in vectors:
            payload = {"tool_name": vec["tool"], "tool_input": vec["input"]}
            with self.subTest(id=vec["id"], name=vec["name"]):
                reason = guard_destructive_git.evaluate(payload)
                if vec["decision"] == "deny":
                    self.assertIsNotNone(reason, f"Expected deny for {vec['id']} ({vec['input']})")
                    if vec.get("reason_contains"):
                        self.assertIn(vec["reason_contains"].lower(), reason.lower())
                else:
                    self.assertIsNone(reason, f"Expected allow for {vec['id']} ({vec['input']}), got: {reason}")


if __name__ == "__main__":
    unittest.main()
