#!/usr/bin/env python3
"""Tests for skills/orion/scripts/task_checkpoint.py (Task Continuity)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import conftest_paths

TC_SCRIPT = conftest_paths.REPO_ROOT / "skills" / "orion" / "scripts" / "task_checkpoint.py"


class TestTaskCheckpoint(unittest.TestCase):
    def _run(self, state_home: Path, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["ORION_STATE_HOME"] = str(state_home)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.run(
            [sys.executable, "-B", str(TC_SCRIPT), *args],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_init_capture_validate_and_redaction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj = base / "proj_a"
            proj.mkdir()

            secret_tok = "sk-" + "z" * 28
            p_init = self._run(
                state_home, "init",
                "--project-dir", str(proj),
                "--task-id", "T-001",
                "--objective", f"Audit API using {secret_tok}",
                "--next-action", "Inspect schema",
            )
            self.assertEqual(p_init.returncode, 0, p_init.stderr)
            info = json.loads(p_init.stdout)
            ckpt_file = Path(info["path"])
            self.assertTrue(ckpt_file.is_file())
            self.assertNotIn(secret_tok, ckpt_file.read_text(encoding="utf-8"))
            self.assertIn("[REDACTED]", ckpt_file.read_text(encoding="utf-8"))

            p_cap = self._run(
                state_home, "capture",
                "--project-dir", str(proj),
                "--task-id", "T-001",
                "--next-action", "Run tests",
                "--operation", json.dumps({"operation_id": "OP-1", "type": "deploy", "status": "UNKNOWN", "idempotency_ref": "sha256:abc"}),
            )
            self.assertEqual(p_cap.returncode, 0, p_cap.stderr)
            self.assertEqual(json.loads(p_cap.stdout)["generation"], 2)

            p_val = self._run(state_home, "validate", "--project-dir", str(proj), "--task-id", "T-001")
            self.assertEqual(p_val.returncode, 0, p_val.stdout)
            self.assertTrue(json.loads(p_val.stdout)["valid"])

            # Export redacted strips local paths & secrets
            export_path = base / "portable.json"
            p_exp = self._run(state_home, "export-redacted", "--project-dir", str(proj), "--task-id", "T-001", "--out", str(export_path))
            self.assertEqual(p_exp.returncode, 0, p_exp.stderr)
            exported = export_path.read_text(encoding="utf-8")
            self.assertNotIn(secret_tok, exported)
            self.assertIn('"repo_root_ref": "redacted-export"', exported)

    def test_corrupt_latest_falls_back_to_prior_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj = base / "proj_b"
            proj.mkdir()

            p_init = self._run(state_home, "init", "--project-dir", str(proj), "--task-id", "T-002", "--objective", "Step 1", "--next-action", "Continue")
            self.assertEqual(p_init.returncode, 0)
            ckpt_file = Path(json.loads(p_init.stdout)["path"])
            self._run(state_home, "capture", "--project-dir", str(proj), "--task-id", "T-002", "--next-action", "Step 2")

            # Corrupt canonical checkpoint.json and latest generation 000002.json
            ckpt_file.write_text("{corrupt", encoding="utf-8")
            (ckpt_file.parent / "generations" / "000002.json").write_text("{corrupt", encoding="utf-8")

            p_val = self._run(state_home, "validate", "--project-dir", str(proj), "--task-id", "T-002")
            self.assertEqual(p_val.returncode, 1)  # not exact OK
            val_out = json.loads(p_val.stdout)
            self.assertIn("FALLBACK_STALE", val_out["health"])
            self.assertEqual(val_out["generation"], 1)

    def test_project_fingerprint_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj_a = base / "proj_a"
            proj_b = base / "proj_b"
            proj_a.mkdir()
            proj_b.mkdir()

            self._run(state_home, "init", "--project-dir", str(proj_a), "--task-id", "T-ISO", "--objective", "Secret A", "--next-action", "Work A")
            p_list_b = self._run(state_home, "list", "--project-dir", str(proj_b), "--json")
            self.assertEqual(p_list_b.returncode, 0)
            self.assertEqual(json.loads(p_list_b.stdout)["tasks"], [])


if __name__ == "__main__":
    unittest.main()
