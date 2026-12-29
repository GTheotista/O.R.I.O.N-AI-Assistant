#!/usr/bin/env python3
"""Build the Antigravity ORION v2.0 plugin bundle from the single-source repo.

Copies all 23 skills, converts all 10 agents to Antigravity subagent schema
(dropping Claude-specific `model:` and mapping `tools:`), and attaches the
plugin manifest, rules/AGENTS.md, hooks.json, guard script, and banner.

Usage:
    python -B integrations/antigravity/build_plugin.py --dest <plugin_dir>
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

TOOL_MAP = {
    "Read": ["read_file"],
    "Glob": ["read_file"],
    "Grep": ["read_file"],
    "Edit": ["edit_file"],
    "MultiEdit": ["edit_file"],
    "Write": ["write_file"],
    "Bash": ["run_command", "manage_task"],
    "WebSearch": ["search_web"],
    "WebFetch": ["search_web"],
}


def build_plugin(repo_root: Path, dest: Path, backup_root: Path | None = None) -> tuple[int, int]:
    src_skills = repo_root / "skills"
    src_agents = repo_root / "agents"
    src_tpl = repo_root / "integrations" / "antigravity"
    if not src_skills.is_dir() or not src_agents.is_dir() or not src_tpl.is_dir():
        raise FileNotFoundError("Repository must contain skills/, agents/, and integrations/antigravity/.")

    if dest.exists() and backup_root is not None:
        backup_root.mkdir(parents=True, exist_ok=True)
        shutil.copytree(dest, backup_root / dest.name, dirs_exist_ok=True)

    # Update in place (avoid shutil.rmtree, which hits WinError 32 on Windows when
    # Antigravity watches/holds handles inside the live plugin folder).
    for sub in ("skills", "agents", "rules", "scripts", "assets"):
        (dest / sub).mkdir(parents=True, exist_ok=True)

    # 1. Copy plugin metadata, rules, hooks, and guard script
    for rel in ("plugin.json", "hooks.json", "README.md", "rules/AGENTS.md", "scripts/orion_ag_guard.py"):
        shutil.copy2(src_tpl / rel, dest / rel)

    banner = repo_root / "assets" / "orion-banner.jpg"
    if banner.is_file():
        shutil.copy2(banner, dest / "assets" / "orion-banner.jpg")

    # 2. Copy all skills intact (in-place + prune stale files per owned skill)
    skill_count = 0
    owned_skill_names: set[str] = set()
    for d in sorted(src_skills.iterdir()):
        if not d.is_dir() or not (d / "SKILL.md").is_file():
            continue
        owned_skill_names.add(d.name)
        target_skill = dest / "skills" / d.name
        shutil.copytree(
            d,
            target_skill,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
            dirs_exist_ok=True,
        )
        src_rels = {
            p.relative_to(d).as_posix()
            for p in d.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and p.suffix != ".pyc"
        }
        for existing in list(target_skill.rglob("*")):
            if existing.is_file() and existing.relative_to(target_skill).as_posix() not in src_rels:
                try:
                    existing.unlink()
                except OSError:
                    pass
        skill_count += 1

    # 3. Convert all agents to Antigravity subagent schema (model-agnostic)
    agent_count = 0
    owned_agent_files: set[str] = set()
    for f in sorted(src_agents.glob("*.md")):
        owned_agent_files.add(f.name)
        txt = f.read_text(encoding="utf-8")
        parts = txt.split("---", 2)
        fm_raw = parts[1].strip() if len(parts) >= 3 else ""
        body = parts[2].lstrip("\r\n") if len(parts) >= 3 else txt

        m_name = re.search(r"^name:\s*(.+)$", fm_raw, re.M)
        m_desc = re.search(r"^description:\s*(.+)$", fm_raw, re.M)
        m_tools = re.search(r"^tools:\s*(.+)$", fm_raw, re.M)

        name = m_name.group(1).strip() if m_name else f.stem
        desc = m_desc.group(1).strip() if m_desc else json.dumps(f"ORION specialist role: {name}.")
        if not (desc.startswith('"') and desc.endswith('"')):
            desc = json.dumps(desc, ensure_ascii=False)

        if m_tools:
            mapped: list[str] = []
            for tok in (t.strip() for t in m_tools.group(1).split(",") if t.strip()):
                for nt in TOOL_MAP.get(tok, []):
                    if nt not in mapped:
                        mapped.append(nt)
        else:
            mapped = ["read_file", "edit_file", "write_file", "run_command", "manage_task", "search_web"]

        new_fm = (
            f"---\n"
            f"name: {name}\n"
            f"description: {desc}\n"
            f"subagent: true\n"
            f"mainAgent: false\n"
            f"tools: [{', '.join(mapped)}]\n"
            f"---\n\n"
        )
        (dest / "agents" / f.name).write_text(new_fm + body, encoding="utf-8")
        agent_count += 1

    return skill_count, agent_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Build ORION v2.0 Antigravity plugin bundle.")
    parser.add_argument("--dest", required=True, type=Path, help="Target plugin directory (e.g. ~/.gemini/config/plugins/orion)")
    parser.add_argument("--backup-root", type=Path, default=None, help="Optional directory to back up an existing plugin before replacing")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    skills, agents = build_plugin(repo_root, args.dest, args.backup_root)
    print(f"  [ANTIGRAVITY-PLUGIN] {skills} skills, {agents} agents -> {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
