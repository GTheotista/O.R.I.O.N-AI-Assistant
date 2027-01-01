#!/usr/bin/env python3
"""Tests for skills/orion/scripts/hooks/task_continuity.py (opt-in lifecycle hooks)."""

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
HOOK_SCRIPT = conftest_paths.REPO_ROOT / "skills" / "orion" / "scripts" / "hooks" / "task_continuity.py"


class TestTaskContinuityHooks(unittest.TestCase):
    def _env(self, state_home: Path) -> dict[str, str]:
        env = os.environ.copy()
        env["ORION_STATE_HOME"] = str(state_home)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return env

    def _run_hook(self, state_home: Path, event: str, payload: dict) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(HOOK_SCRIPT), "--event", event],
            input=json.dumps(payload),
            env=self._env(state_home),
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def _init_task(self, state_home: Path, proj: Path, task_id: str) -> Path:
        proc = subprocess.run(
            [sys.executable, "-B", str(TC_SCRIPT), "init", "--project-dir", str(proj), "--task-id", task_id, "--objective", f"Obj {task_id}", "--next-action", "Next step"],
            env=self._env(state_home),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return Path(json.loads(proc.stdout)["path"])

    def test_stop_failure_is_log_only_and_redacts_secrets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj = base / "proj"
            proj.mkdir()
            ckpt = self._init_task(state_home, proj, "T-SF")

            secret = "sk-" + "q" * 24
            proc = self._run_hook(
                state_home, "StopFailure",
                {"cwd": str(proj), "session_id": "s-1", "error": "invalid_request", "error_details": f"bad payload token={secret}"},
            )
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout.strip(), "")  # zero decision control
            incidents = list((ckpt.parent / "incidents").glob("*.json"))
            self.assertEqual(len(incidents), 1)
            inc_text = incidents[0].read_text(encoding="utf-8")
            self.assertNotIn(secret, inc_text)
            self.assertIn('"status_evidence": "INVALID_REQUEST_ONLY"', inc_text)

    def test_session_start_single_and_multiple_tasks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj = base / "proj"
            proj.mkdir()
            self._init_task(state_home, proj, "T-ONE")

            p1 = self._run_hook(state_home, "SessionStart", {"cwd": str(proj)})
            self.assertEqual(p1.returncode, 0)
            ctx1 = json.loads(p1.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("T-ONE", ctx1)
            self.assertIn("CLEAN_RESUME", ctx1)

            self._init_task(state_home, proj, "T-TWO")
            p2 = self._run_hook(state_home, "SessionStart", {"cwd": str(proj)})
            ctx2 = json.loads(p2.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("2 active checkpoints", ctx2)
            self.assertIn("Do NOT silently pick one", ctx2)

    def test_pre_compact_bounded_and_post_compact_does_not_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            state_home = base / "state"
            proj = base / "proj"
            proj.mkdir()
            ckpt = self._init_task(state_home, proj, "T-CMP")
            before = ckpt.read_bytes()

            p_pre = self._run_hook(state_home, "PreCompact", {"cwd": str(proj)})
            self.assertEqual(p_pre.returncode, 0)
            self.assertTrue(0 < len(p_pre.stdout) <= 10_000)
            self.assertIn("T-CMP", p_pre.stdout)

            p_post = self._run_hook(state_home, "PostCompact", {"cwd": str(proj), "compact_summary": "lossy summary"})
            self.assertEqual(p_post.returncode, 0)
            self.assertEqual(ckpt.read_bytes(), before)  # canonical checkpoint untouched
            journal = (ckpt.parent / "journal.jsonl").read_text(encoding="utf-8")
            self.assertIn("post_compact", journal)


if __name__ == "__main__":
    unittest.main()
