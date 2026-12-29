#!/usr/bin/env python3
"""Vector and parity tests for Antigravity orion_ag_guard.py (SR-12).

Uses Antigravity's exact camelCase contract: toolCall.args.CommandLine / Path.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

import conftest_paths
import guard_allowlist_tamper
import guard_destructive_git
import guard_secrets
import orion_ag_guard


def _claude_decision(tool: str, ti: dict) -> str:
    payload = {"tool_name": tool, "tool_input": ti}
    if any(m.evaluate(payload) for m in (guard_secrets, guard_destructive_git, guard_allowlist_tamper)):
        return "deny"
    return "allow"


class TestAntigravityGuard(unittest.TestCase):
    def test_antigravity_vectors(self) -> None:
        vectors = json.loads((conftest_paths.VECTORS_DIR / "antigravity.json").read_text(encoding="utf-8"))
        for vec in vectors:
            with self.subTest(id=vec["id"], name=vec["name"]):
                decision, _ = orion_ag_guard.evaluate(vec["payload"])
                self.assertEqual(decision, vec["decision"], f"Mismatch on {vec['id']}: {vec['payload']}")

    def test_malformed_cli_fails_closed(self) -> None:
        script = conftest_paths.AG_GUARD_DIR / "orion_ag_guard.py"
        for raw in ("", "not json", "[]", '{"toolCall": "bad"}', '{"toolCall": {"name": "run_command", "args": 123}}'):
            with self.subTest(raw=raw):
                proc = subprocess.run(
                    [sys.executable, "-B", str(script)],
                    input=raw,
                    text=True,
                    capture_output=True,
                    check=True,
                )
                out = json.loads(proc.stdout)
                self.assertEqual(out["decision"], "deny")

    def test_parity_with_claude_shell_vectors(self) -> None:
        for fname in ("secrets.json", "destructive_git.json", "allowlist_tamper.json"):
            vectors = json.loads((conftest_paths.VECTORS_DIR / fname).read_text(encoding="utf-8"))
            for vec in vectors:
                if vec["tool"] not in ("Bash", "PowerShell"):
                    continue
                cmd = vec["input"]["command"]
                claude_dec = _claude_decision(vec["tool"], vec["input"])
                ag_dec, _ = orion_ag_guard.evaluate(
                    {"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}}
                )
                with self.subTest(file=fname, id=vec["id"]):
                    self.assertEqual(ag_dec, claude_dec, f"Parity mismatch on {fname}:{vec['id']} ({cmd!r})")


if __name__ == "__main__":
    unittest.main()
