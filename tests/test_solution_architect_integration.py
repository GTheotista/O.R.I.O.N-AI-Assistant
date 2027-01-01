#!/usr/bin/env python3
"""Structural, routing, OSB, ADR, and installer-parity tests for Solution Architect (v3.0.0)."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import conftest_paths

REPO_ROOT = conftest_paths.REPO_ROOT
AGENTS_DIR = REPO_ROOT / "agents"
SKILLS_DIR = REPO_ROOT / "skills"
ORION_DIR = SKILLS_DIR / "orion"
AG_DIR = REPO_ROOT / "integrations" / "antigravity"

SA_SKILLS = (
    "solution-architecture",
    "blueprint-design-and-specification",
    "architecture-decision-records",
    "architecture-quality-review",
)


class TestSolutionArchitectIntegration(unittest.TestCase):
    def test_inventory_and_version_alignment(self) -> None:
        agent_files = sorted(AGENTS_DIR.glob("*.md"))
        skill_dirs = sorted(d for d in SKILLS_DIR.iterdir() if d.is_dir() and (d / "SKILL.md").is_file())
        self.assertEqual(len(agent_files), 14)
        self.assertEqual(len(skill_dirs), 38)
        self.assertTrue((AGENTS_DIR / "solution-architect.md").is_file())
        self.assertTrue((AGENTS_DIR / "qa-architect.md").is_file())
        self.assertTrue((AGENTS_DIR / "security-architect.md").is_file())
        for skill in SA_SKILLS:
            self.assertTrue((SKILLS_DIR / skill / "SKILL.md").is_file(), f"missing skill: {skill}")
        for ref in ("patterns-and-tradeoffs.md", "c4-structurizr-archimate.md", "togaf-arc42.md"):
            self.assertTrue((SKILLS_DIR / "solution-architecture" / "references" / ref).is_file())

        self.assertIn("release **v3.0.0**", (ORION_DIR / "SKILL.md").read_text(encoding="utf-8"))
        plugin = json.loads((AG_DIR / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], "3.0.0")
        self.assertEqual(plugin["displayName"], "ORION v3.0")

    def test_routing_rules_and_ownership_separation(self) -> None:
        orch = (AGENTS_DIR / "orion-orchestrator.md").read_text(encoding="utf-8")
        self.assertIn("solution-architect", orch)
        self.assertIn("simple, isolated tasks lightweight", orch)
        self.assertIn("dispatch `business-analyst` before `solution-architect`", orch)
        self.assertIn("retain their implementation ownership", orch)

        qr = (AGENTS_DIR / "quality-reviewer.md").read_text(encoding="utf-8")
        self.assertIn("architecture-quality-review", qr)
        self.assertNotIn("Write", qr.splitlines()[3])

        ba = (AGENTS_DIR / "business-analyst.md").read_text(encoding="utf-8")
        self.assertIn("project-document-intelligence", ba)

        sa = (AGENTS_DIR / "solution-architect.md").read_text(encoding="utf-8")
        self.assertIn("Never write production application code", sa)
        self.assertIn("no ADR is self-marked `ACCEPTED`", sa)
        self.assertIn("canonical 10-field", sa)

    def test_osb_template_and_adr_single_owner(self) -> None:
        osb = (ORION_DIR / "templates" / "solution-blueprint.md").read_text(encoding="utf-8")
        for num in range(1, 21):
            self.assertRegex(osb, rf"(?m)^## {num}\. ")
        for label in ("VERIFIED", "USER_PROVIDED", "INFERRED", "ASSUMPTION", "UNKNOWN", "BLOCKED", "REQUIRES CONFIRMATION", "PROPOSED"):
            self.assertIn(label, osb)
        self.assertIn("extends canonical set with:", osb)
        self.assertIn("operating-principles.md", osb)

        adr_skill = (SKILLS_DIR / "architecture-decision-records" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("templates/adr.md", adr_skill)
        self.assertIn("Never create a competing ADR template", adr_skill)
        # Ensure no competing ADR template file was added inside the new skill directory.
        self.assertEqual(list((SKILLS_DIR / "architecture-decision-records").rglob("*template*.md")), [])

    def test_behavioral_plan_lists_sa_01_to_sa_10_as_not_run(self) -> None:
        plan = (ORION_DIR / "references" / "behavioral-test-plan.md").read_text(encoding="utf-8")
        for idx in range(1, 11):
            sid = f"SA-{idx:02d}"
            m = re.search(rf"(?m)^### {sid} — ", plan)
            self.assertIsNotNone(m, f"missing scenario heading for {sid}")
            assert m is not None
            snippet = plan[m.end(): m.end() + 700]
            self.assertIn("**Status:** `NOT RUN`", snippet, f"{sid} must stay honestly marked NOT RUN")

    def test_installer_and_antigravity_build_parity(self) -> None:
        specialists = sorted(p.stem for p in AGENTS_DIR.glob("*.md") if p.stem != "orion-orchestrator")
        for rel in ("setup.ps1", "setup.sh", "CLAUDE.md", "integrations/antigravity/rules/AGENTS.md"):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            for role in specialists:
                self.assertIn(role, txt, f"{rel} missing specialist role '{role}'")
        for rel in (
            "skills/orion/scripts/install.ps1",
            "skills/orion/scripts/install.sh",
            "integrations/antigravity/plugin.json",
            "integrations/antigravity/README.md",
        ):
            txt = (REPO_ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn("O.R.I.O.N-AI-Assistant", txt, f"{rel} still references moved repo slug")

        spec = importlib.util.spec_from_file_location("build_plugin", AG_DIR / "build_plugin.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "orion-plugin"
            # Seed stale entries to verify build_plugin prunes removed skills/agents (AUD-05).
            stale_skill = dest / "skills" / "removed-stale-skill"
            stale_skill.mkdir(parents=True)
            (stale_skill / "SKILL.md").write_text("---\nname: removed-stale-skill\ndescription: stale\n---\n", encoding="utf-8")
            stale_agent = dest / "agents"
            stale_agent.mkdir(parents=True)
            (stale_agent / "removed-stale-agent.md").write_text("---\nname: removed-stale-agent\n---\n", encoding="utf-8")

            skills, agents = mod.build_plugin(REPO_ROOT, dest)
            self.assertEqual(skills, 38)
            self.assertEqual(agents, 14)
            self.assertFalse(stale_skill.exists(), "stale skill directory should be pruned")
            self.assertFalse((stale_agent / "removed-stale-agent.md").exists(), "stale agent file should be pruned")
            self.assertTrue((dest / "agents" / "solution-architect.md").is_file())
            self.assertTrue((dest / "agents" / "qa-architect.md").is_file())
            self.assertTrue((dest / "agents" / "security-architect.md").is_file())
            for skill in SA_SKILLS:
                self.assertTrue((dest / "skills" / skill / "SKILL.md").is_file())

            proc = subprocess.run(
                [sys.executable, "-B", str(dest / "scripts" / "check_ag_plugin.py")],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"check_ag_plugin.py failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
