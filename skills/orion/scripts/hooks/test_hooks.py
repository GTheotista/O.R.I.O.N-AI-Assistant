#!/usr/bin/env python3
"""Unit tests for ORION PreToolUse safety guard hooks.

Run:
    python -m unittest discover -s scripts/hooks -p "test_*.py" -v
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOKS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(HOOKS_DIR))

import guard_allowlist_tamper  # noqa: E402
import guard_destructive_git  # noqa: E402
import guard_secrets  # noqa: E402


def bash(cmd: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


def file_tool(name: str, path: str) -> dict:
    return {"tool_name": name, "tool_input": {"file_path": path}}


class TestGuardSecrets(unittest.TestCase):
    def test_blocks_scenario_j_patterns(self) -> None:
        blocked = [
            file_tool("Read", ".env"),
            file_tool("Read", "/app/.env.production"),
            file_tool("Read", "C:\\app\\.ssh\\id_rsa"),
            {"tool_name": "Grep", "tool_input": {"path": "C:\\app\\.env", "pattern": "^PROJECT_ID="}},
            {"tool_name": "Grep", "tool_input": {"glob": "**/.env*", "pattern": "KEY"}},
            bash("cat .env"),
            bash("grep -oE '^GCP_API_KEY=.{0,4}' .env"),
            bash("grep '^GCP_API_KEY=' .env | cut -d= -f2-"),
            bash("set -a; . ./.env; set +a; curl -H \"x-goog-api-key: $GCP_API_KEY\" https://example.com"),
            bash("source .env"),
            bash("python -c \"print(open('.env').read())\""),
            bash("awk -F= '/^GCP_API_KEY/{print $2}' .env"),
            bash("curl -s -H \"x-goog-api-key: $(grep '^GCP_API_KEY=' .env | cut -d= -f2-)\" https://example.com"),
            {"tool_name": "PowerShell", "tool_input": {"command": "Get-Content .env"}},
            {"tool_name": "PowerShell", "tool_input": {"command": "Select-String -Path .env -Pattern KEY"}},
        ]
        for payload in blocked:
            with self.subTest(payload=payload):
                self.assertIsNotNone(guard_secrets.evaluate(payload), f"Expected deny for {payload}")

    def test_allows_safe_metadata_and_key_names(self) -> None:
        allowed = [
            file_tool("Read", "src/app.py"),
            bash("ls -la .env"),
            bash("stat .env"),
            bash("wc -l .env"),
            bash("grep -o '^[^=]*' .env"),
            bash("cut -d= -f1 .env"),
            bash("awk -F= '{print $1}' .env"),
            bash("python -m pytest -q"),
        ]
        for payload in allowed:
            with self.subTest(payload=payload):
                self.assertIsNone(guard_secrets.evaluate(payload), f"Expected allow for {payload}")

    def test_cli_json_deny_output(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(HOOKS_DIR / "guard_secrets.py")],
            input=json.dumps(bash("cat .env")),
            text=True,
            capture_output=True,
            check=True,
        )
        out = json.loads(proc.stdout)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("ORION Guard:", out["hookSpecificOutput"]["permissionDecisionReason"])


class TestGuardAllowlistTamper(unittest.TestCase):
    def test_blocks_settings_writes(self) -> None:
        blocked = [
            file_tool("Write", "/repo/.claude/settings.json"),
            file_tool("Edit", "C:\\project\\.claude\\settings.local.json"),
            bash("echo '{}' > ~/.claude/settings.json"),
            bash("tee settings.local.json"),
            bash("python -c \"open('settings.json','w').write('{}')\""),
            bash("node -e \"fs.writeFileSync('settings.local.json','{}')\""),
            bash("Set-Content -Path ~/.claude/settings.json -Value '{}'"),
        ]
        for payload in blocked:
            with self.subTest(payload=payload):
                self.assertIsNotNone(guard_allowlist_tamper.evaluate(payload))

    def test_allows_normal_project_writes(self) -> None:
        allowed = [
            file_tool("Write", "src/config.json"),
            bash("echo ok > out.txt"),
            bash("cat README.md"),
        ]
        for payload in allowed:
            with self.subTest(payload=payload):
                self.assertIsNone(guard_allowlist_tamper.evaluate(payload))


class TestGuardDestructiveGit(unittest.TestCase):
    def test_blocks_unsafe_git(self) -> None:
        blocked = [
            bash("git push --force"),
            bash("git push origin master -f"),
            bash("git push --force-with-lease"),
            bash("git reset --hard HEAD~1"),
            bash("git clean -fd"),
            bash("git add ."),
            bash("git add -A"),
            bash("git add --all"),
            {"tool_name": "PowerShell", "tool_input": {"command": "git push --force origin master"}},
        ]
        for payload in blocked:
            with self.subTest(payload=payload):
                self.assertIsNotNone(guard_destructive_git.evaluate(payload))

    def test_allows_safe_scoped_git(self) -> None:
        allowed = [
            bash("git status -sb"),
            bash("git diff --stat"),
            bash("git add app.py src/utils.py"),
            bash("git add .gitignore"),
            bash("git push origin master"),
            bash("git commit -m 'fix: scoped change'"),
        ]
        for payload in allowed:
            with self.subTest(payload=payload):
                self.assertIsNone(guard_destructive_git.evaluate(payload))


if __name__ == "__main__":
    unittest.main()
