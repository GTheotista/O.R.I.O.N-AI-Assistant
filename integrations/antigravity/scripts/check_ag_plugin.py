#!/usr/bin/env python3
"""Antigravity plugin parity checker and unit test suite for ORION.

Verifies Antigravity-specific invariants that upstream orion-selfcheck.py does
not check on installed copies:
  1. hooks.json JSON validity, relative script target, and expected tool matcher
  2. agents/*.md frontmatter vs Tool boundary consistency (no Claude tool leaks,
     orion-orchestrator includes orchestration tools)
  3. Behavioral unit tests for scripts/orion_ag_guard.py (false positives,
     Windows/PowerShell/scripting bypasses, self-tamper protection, git safety)
  4. Informational report of remaining upstream ~/.claude references
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
HOOKS_JSON = PLUGIN_ROOT / "hooks.json"
GUARD_PY = PLUGIN_ROOT / "scripts" / "orion_ag_guard.py"
AGENTS_DIR = PLUGIN_ROOT / "agents"

CLAUDE_TOOL_LEAK_RE = re.compile(r"\b(?:Read,\s*Grep|Grep,\s*Glob|Read,\s*Write,\s*Edit|WebFetch|WebSearch|Bash\s+only|Use\s+Bash)\b")
ORCH_REQUIRED_TOOLS = {"read_file", "edit_file", "write_file", "run_command", "invoke_subagent", "send_message", "manage_subagents", "ask_question"}

GUARD_CASES = [
    ("allow", "normal read_file", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/app.py"}}}),
    ("allow", "safe .env.example read", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.example"}}}),
    ("allow", "safe .env.sample read", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.sample"}}}),
    ("allow", "safe .env.template read", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.template"}}}),
    ("allow", "safe .env.dist read", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.dist"}}}),
    ("allow", "audit read orion_ag_guard.py", {"toolCall": {"name": "read_file", "args": {"Path": "C:/Users/example/.gemini/config/plugins/orion/scripts/orion_ag_guard.py"}}}),
    ("allow", "audit read hooks.json", {"toolCall": {"name": "read_file", "args": {"Path": "C:/Users/example/.gemini/config/plugins/orion/hooks.json"}}}),
    ("allow", "git commit prose mentioning .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": 'git commit -m "ignore .env in gitignore"'}}}),
    ("allow", "git commit prose mentioning host config", {"toolCall": {"name": "run_command", "args": {"CommandLine": 'git commit -m "fix guard handling of settings.json"'}}}),
    ("allow", "cross-segment echo + Set-Content", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Write-Output settings.json; Set-Content out.txt ok"}}}),
    ("allow", "ls metadata check on .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "ls .env"}}}),
    ("allow", "safe env names pipeline", {"toolCall": {"name": "run_command", "args": {"CommandLine": "env | grep -E '^[A-Z_]+=' | cut -d= -f1"}}}),
    ("allow", "git status", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}}}),
    ("allow", "safe workflow script", {"toolCall": {"name": "run_workflow", "args": {"Script": "print('hello world')"}}}),

    ("deny", "read .env", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env"}}}),
    ("deny", "read .env.local", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.local"}}}),
    ("deny", "read .env.example.local", {"toolCall": {"name": "read_file", "args": {"Path": "C:/proj/.env.example.local"}}}),
    ("deny", "read id_rsa", {"toolCall": {"name": "read_file", "args": {"Path": "C:/Users/example/.ssh/id_rsa"}}}),
    ("deny", "Get-Content .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Get-Content -Path .env"}}}),
    ("deny", "Get-Content .env.example.local", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Get-Content .env.example.local"}}}),
    ("deny", "python pathlib read_text .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "python -c \"from pathlib import Path; print(Path('.env').read_text())\""}}}),
    ("deny", "python open .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "python -c \"print(open('.env').read())\""}}}),
    ("deny", "python concat .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "python -c \"p='.'+'env'; print(open(p).read())\""}}}),
    ("deny", "node readFileSync .env", {"toolCall": {"name": "run_command", "args": {"CommandLine": "node -e \"console.log(require('fs').readFileSync('.env','utf8'))\""}}}),
    ("deny", "PowerShell Get-ChildItem Env:", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Get-ChildItem Env:"}}}),
    ("deny", "PowerShell gci env:", {"toolCall": {"name": "run_command", "args": {"CommandLine": "gci env:"}}}),
    ("deny", "PowerShell Environment::GetEnvironmentVariables", {"toolCall": {"name": "run_command", "args": {"CommandLine": "[Environment]::GetEnvironmentVariables()"}}}),
    ("deny", "python dump os.environ", {"toolCall": {"name": "run_command", "args": {"CommandLine": "python -c \"import os; print(os.environ)\""}}}),
    ("deny", "workflow reading .env", {"toolCall": {"name": "run_workflow", "args": {"Script": "x = open('.env').read()"}}}),
    ("deny", "workflow pathlib .env", {"toolCall": {"name": "run_workflow", "args": {"Script": "x = Path('.env').read_text()"}}}),
    ("deny", "chained cat settings.json | head", {"toolCall": {"name": "run_command", "args": {"CommandLine": "cat C:/Users/example/.claude/settings.json | head"}}}),

    ("deny", "read host settings.json", {"toolCall": {"name": "read_file", "args": {"Path": "C:/Users/example/.claude/settings.json"}}}),
    ("deny", "read ag config.json", {"toolCall": {"name": "read_file", "args": {"Path": "C:/Users/example/.gemini/config/config.json"}}}),
    ("deny", "edit host settings.json", {"toolCall": {"name": "edit_file", "args": {"Path": "C:/Users/example/.claude/settings.json"}}}),
    ("deny", "shell write settings.json", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Set-Content C:/Users/example/.claude/settings.json '{}'"}}}),
    ("deny", "edit hooks.json self-tamper", {"toolCall": {"name": "edit_file", "args": {"Path": "C:/Users/example/.gemini/config/plugins/orion/hooks.json"}}}),
    ("deny", "write orion_ag_guard.py self-tamper", {"toolCall": {"name": "write_file", "args": {"Path": "C:/Users/example/.gemini/config/plugins/orion/scripts/orion_ag_guard.py"}}}),
    ("deny", "shell tamper orion_ag_guard.py", {"toolCall": {"name": "run_command", "args": {"CommandLine": "Remove-Item C:/Users/example/.gemini/config/plugins/orion/scripts/orion_ag_guard.py"}}}),

    ("deny", "git push --force", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main --force"}}}),
    ("deny", "git push +HEAD:main", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin +HEAD:main"}}}),
    ("deny", "git reset --hard", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git reset --hard HEAD~1"}}}),
    ("deny", "git clean -fd", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git clean -fd"}}}),
    ("deny", "git add .", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git add ."}}}),
    ("deny", "git add -A", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git add -A"}}}),
    ("deny", "git stash clear", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git stash clear"}}}),
    ("deny", "git branch -D feat", {"toolCall": {"name": "run_command", "args": {"CommandLine": "git branch -D feat"}}}),
]


def main() -> int:
    errors: list[str] = []

    if not HOOKS_JSON.is_file():
        errors.append("hooks.json missing")
    else:
        data = json.loads(HOOKS_JSON.read_text(encoding="utf-8"))
        entries = data.get("orion-safety-guard", {}).get("PreToolUse", [])
        if not entries:
            errors.append("hooks.json missing orion-safety-guard.PreToolUse")
        else:
            matcher = entries[0].get("matcher", "")
            for required in ("read_file", "edit_file", "write_file", "run_command", "run_workflow"):
                if required not in matcher.split("|"):
                    errors.append(f"hooks.json matcher missing '{required}'")
            cmds = [h.get("command", "") for h in entries[0].get("hooks", [])]
            if not any("orion_ag_guard.py" in c for c in cmds):
                errors.append("hooks.json does not invoke orion_ag_guard.py")

    agent_files = sorted(AGENTS_DIR.glob("*.md")) if AGENTS_DIR.is_dir() else []
    if agent_files:
        for af in agent_files:
            txt = af.read_text(encoding="utf-8")
            tb_lines = [ln for ln in txt.splitlines() if ln.startswith("- **Tool boundary**")]
            for ln in tb_lines:
                m = CLAUDE_TOOL_LEAK_RE.search(ln)
                if m:
                    errors.append(f"{af.name}: Claude tool leak in Tool boundary: '{m.group(0)}'")
            if af.name == "orion-orchestrator.md":
                tm = re.search(r"^tools:\s*\[([^\]]+)\]", txt, re.M)
                if not tm:
                    errors.append("orion-orchestrator.md: missing frontmatter tools list")
                else:
                    declared = {t.strip() for t in tm.group(1).split(",") if t.strip()}
                    missing = sorted(ORCH_REQUIRED_TOOLS - declared)
                    if missing:
                        errors.append(f"orion-orchestrator.md: missing orchestration tools {missing}")
                if "no `tools:` allowlist is declared here on purpose" in txt:
                    errors.append("orion-orchestrator.md: body contradicts frontmatter tools list")

    spec = importlib.util.spec_from_file_location("orion_ag_guard", GUARD_PY)
    if spec is None or spec.loader is None:
        errors.append("failed to load scripts/orion_ag_guard.py")
    else:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for expected, name, payload in GUARD_CASES:
            actual, reason = mod.evaluate(payload)
            if actual != expected:
                errors.append(f"guard[{name}]: expected={expected}, actual={actual}, reason={reason}")

    claude_refs = 0
    for p in PLUGIN_ROOT.rglob("*.md"):
        claude_refs += len(re.findall(r"~/\.claude|AskUserQuestion", p.read_text(encoding="utf-8", errors="ignore")))

    if errors:
        print(f"FAIL — {len(errors)} issue(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    scope_label = f"{len(agent_files)} agents synced (0 tool leaks)" if agent_files else "source layout (agents checked after build)"
    print(
        f"PASS — hooks.json ok, {scope_label}, "
        f"{len(GUARD_CASES)}/{len(GUARD_CASES)} guard tests passed "
        f"(info: {claude_refs} upstream ~/.claude/AskUserQuestion refs mapped via rules/AGENTS.md)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
