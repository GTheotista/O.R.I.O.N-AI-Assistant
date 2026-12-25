#!/usr/bin/env python3
"""ORION release verification runner.

Runs:
1. Structural self-check (`scripts/orion-selfcheck.py`).
2. Deterministic PreToolUse hook unit tests (`scripts/hooks/test_hooks.py`).
3. SKILL.md size/token-budget check (target <= 16,384 bytes / ~4,096 est. tokens).
4. Optional SHA-256 manifest generation (`--write-manifest PATH`).

Usage:
    python scripts/verify-release.py
    python scripts/verify-release.py --strict
    python scripts/verify-release.py --write-manifest MANIFEST.sha256
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ORION_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ORION_ROOT.parent
AGENTS_DIR = SKILLS_DIR.parent / "agents"
SKILL_MD_MAX_BYTES = 16384


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_distribution_files() -> list[Path]:
    files: list[Path] = []
    for base in (SKILLS_DIR, AGENTS_DIR):
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if ".git" in p.parts or "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            files.append(p)
    return files


def run_step(title: str, cmd: list[str]) -> bool:
    print(f"=== {title} ===")
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(cmd, cwd=str(ORION_ROOT), env=env)
    ok = proc.returncode == 0
    print(f"-> {'PASS' if ok else 'FAIL'} (exit {proc.returncode})\n")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify ORION release readiness.")
    parser.add_argument("--strict", action="store_true", help="Pass --strict to orion-selfcheck.py")
    parser.add_argument("--write-manifest", type=Path, help="Write SHA-256 manifest to this path")
    args = parser.parse_args()

    selfcheck_cmd = [sys.executable, "-B", str(ORION_ROOT / "scripts" / "orion-selfcheck.py")]
    if args.strict:
        selfcheck_cmd.append("--strict")

    ok_self = run_step("1/3 Structural self-check", selfcheck_cmd)
    ok_hooks = run_step(
        "2/3 PreToolUse hook unit tests",
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(ORION_ROOT / "scripts" / "hooks"), "-p", "test_*.py", "-v"],
    )

    print("=== 3/3 SKILL.md token budget ===")
    skill_bytes = (ORION_ROOT / "SKILL.md").stat().st_size
    est_tokens = skill_bytes // 4
    ok_budget = skill_bytes <= SKILL_MD_MAX_BYTES
    print(f"SKILL.md: {skill_bytes} bytes (~{est_tokens} est. tokens), limit {SKILL_MD_MAX_BYTES} bytes")
    print(f"-> {'PASS' if ok_budget else 'FAIL'}\n")

    dist_files = collect_distribution_files()
    print(f"Distribution files inventoried: {len(dist_files)}")

    if args.write_manifest:
        root_base = SKILLS_DIR.parent
        lines = [f"{sha256_file(p)}  {p.relative_to(root_base).as_posix()}" for p in dist_files]
        args.write_manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Wrote SHA-256 manifest ({len(lines)} entries) to {args.write_manifest}")

    overall = ok_self and ok_hooks and ok_budget
    print(f"RELEASE VERIFICATION: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
