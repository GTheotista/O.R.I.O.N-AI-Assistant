#!/usr/bin/env python3
"""Verify release gate rejects unbacked behavioral claims and tampered guards (SR-04, SR-06)."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import conftest_paths


class TestReleaseGate(unittest.TestCase):
    def test_rejects_tampered_guard_in_temp_copy(self) -> None:
        if os.environ.get("ORION_RELEASE_GATE_SUBPROCESS") == "1":
            self.skipTest("Skipping nested recursion inside verify-release subprocess")
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "repo"
            shutil.copytree(conftest_paths.REPO_ROOT / "skills", dst / "skills")
            shutil.copytree(conftest_paths.REPO_ROOT / "agents", dst / "agents")
            shutil.copytree(conftest_paths.REPO_ROOT / "integrations", dst / "integrations")
            shutil.copytree(conftest_paths.REPO_ROOT / "tests", dst / "tests")

            guard = dst / "skills" / "orion" / "scripts" / "hooks" / "guard_common.py"
            guard.write_text(guard.read_text(encoding="utf-8") + "\n# tampered\n", encoding="utf-8")

            env = os.environ.copy()
            env["ORION_RELEASE_GATE_SUBPROCESS"] = "1"
            proc = subprocess.run(
                [sys.executable, "-B", str(dst / "skills" / "orion" / "scripts" / "verify-release.py"), "--require-repo-tests"],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertNotEqual(proc.returncode, 0, "Expected release gate to fail on tampered guard_common.py")

    def test_rejects_missing_repo_tests_when_required(self) -> None:
        if os.environ.get("ORION_RELEASE_GATE_SUBPROCESS") == "1":
            self.skipTest("Skipping nested recursion inside verify-release subprocess")
        with tempfile.TemporaryDirectory() as tmp:
            dst = Path(tmp) / "repo"
            shutil.copytree(conftest_paths.REPO_ROOT / "skills", dst / "skills")
            shutil.copytree(conftest_paths.REPO_ROOT / "agents", dst / "agents")
            env = os.environ.copy()
            env["ORION_RELEASE_GATE_SUBPROCESS"] = "1"
            proc = subprocess.run(
                [sys.executable, "-B", str(dst / "skills" / "orion" / "scripts" / "verify-release.py"), "--require-repo-tests"],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertNotEqual(proc.returncode, 0, "Expected --require-repo-tests to fail when tests/ is absent")


if __name__ == "__main__":
    unittest.main()
