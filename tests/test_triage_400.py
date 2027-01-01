#!/usr/bin/env python3
"""Vector and contract tests for claude-api-error-triage/scripts/triage_400.py."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest

import conftest_paths

TRIAGE_SCRIPT = conftest_paths.REPO_ROOT / "skills" / "claude-api-error-triage" / "scripts" / "triage_400.py"


class TestTriage400(unittest.TestCase):
    def _run_cli(self, text: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(TRIAGE_SCRIPT), "--stdin", "--json"],
            input=text,
            text=True,
            encoding="utf-8",
            capture_output=True,
        )

    def test_vectors(self) -> None:
        vectors = json.loads((conftest_paths.VECTORS_DIR / "claude_400_errors.json").read_text(encoding="utf-8"))
        for vec in vectors:
            with self.subTest(id=vec["id"]):
                proc = self._run_cli(vec["text"])
                self.assertEqual(proc.returncode, 0, f"stderr={proc.stderr}")
                out = json.loads(proc.stdout)
                self.assertEqual(out["category"], vec["expected_category"])
                if "expected_status_evidence" in vec:
                    self.assertEqual(out["status_evidence"], vec["expected_status_evidence"])
                if "expected_confidence" in vec:
                    self.assertEqual(out["confidence"], vec["expected_confidence"])
                if "expected_route" in vec:
                    self.assertEqual(out["route_to"], vec["expected_route"])
                if "expected_ambiguous_contains" in vec:
                    self.assertIn(vec["expected_ambiguous_contains"], out["ambiguous_with"])
                if vec.get("expect_replacement_char"):
                    self.assertTrue(out["contains_replacement_char"])
                if "must_not_contain" in vec:
                    self.assertNotIn(vec["must_not_contain"], proc.stdout)

    def test_deterministic_output(self) -> None:
        sample = "HTTP 400: unexpected tool_use_id found in tool_result blocks"
        a = self._run_cli(sample).stdout
        b = self._run_cli(sample).stdout
        self.assertEqual(a, b)

    def test_rejects_env_file_path_and_raw_secret(self) -> None:
        p_env = subprocess.run(
            [sys.executable, "-B", str(TRIAGE_SCRIPT), "--file", ".env", "--json"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(p_env.returncode, 4)

        fake_tok = "sk-" + "a" * 32
        p_sec = self._run_cli(fake_tok)
        self.assertEqual(p_sec.returncode, 4)
        self.assertNotIn(fake_tok, p_sec.stdout + p_sec.stderr)

    def test_empty_input_exit_3(self) -> None:
        p_empty = self._run_cli("   \n  ")
        self.assertEqual(p_empty.returncode, 3)


if __name__ == "__main__":
    unittest.main()
