#!/usr/bin/env python3
"""ORION release verification runner.

Runs four steps:
1. Structural self-check (`scripts/orion-selfcheck.py`).
2. Repo-root guard vector & contract tests (`tests/test_*.py`, outside the distribution).
3. SKILL.md size/token-budget check (target <= 16,384 bytes / ~4,096 est. tokens).
4. Pinned SHA-256 manifest verification:
   - Control-plane hooks manifest (`tests/hooks.sha256.expected` & `scripts/hooks.sha256`)
   - Exact distribution file-set manifest (`tests/distribution-files.sha256.expected`)

Usage:
    python -B skills/orion/scripts/verify-release.py
    python -B skills/orion/scripts/verify-release.py --strict
    python -B skills/orion/scripts/verify-release.py --installed-copy
    python -B skills/orion/scripts/verify-release.py --write-hooks-manifest
    python -B skills/orion/scripts/verify-release.py --write-distribution-manifest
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
REPO_ROOT = SKILLS_DIR.parent
AGENTS_DIR = REPO_ROOT / "agents"
SKILL_MD_MAX_BYTES = 16384

CONTROL_PLANE_FILES = (
    "skills/orion/scripts/hooks/guard_common.py",
    "skills/orion/scripts/hooks/guard_secrets.py",
    "skills/orion/scripts/hooks/guard_destructive_git.py",
    "skills/orion/scripts/hooks/guard_allowlist_tamper.py",
    "skills/orion/scripts/hooks/task_continuity.py",
    "skills/orion/scripts/task_checkpoint.py",
    "integrations/antigravity/scripts/orion_ag_guard.py",
)

HOOKS_MANIFEST_PKG = ORION_ROOT / "scripts" / "hooks.sha256"
HOOKS_MANIFEST_EXPECTED = REPO_ROOT / "tests" / "hooks.sha256.expected"
DIST_MANIFEST_EXPECTED = REPO_ROOT / "tests" / "distribution-files.sha256.expected"


TEXT_SUFFIXES = {".md", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".txt", ".toml", ".cfg", ".ini", ".csv"}


def sha256_file(path: Path) -> str:
    data = path.read_bytes()
    # Normalize CRLF -> LF for text files so pinned manifests match identically
    # across Windows checkouts and Linux/macOS CI runners.
    if path.suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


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


def format_manifest(entries: list[tuple[str, str]]) -> str:
    ordered = sorted(entries, key=lambda pair: pair[0])
    return "".join(f"{digest}  {rel}\n" for rel, digest in ordered)


def parse_manifest(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        out[rel] = digest
    return out


def write_hooks_manifest() -> int:
    entries: list[tuple[str, str]] = []
    for rel in CONTROL_PLANE_FILES:
        target = REPO_ROOT / rel
        if not target.is_file():
            print(f"ERROR: control-plane file missing: {rel}", file=sys.stderr)
            return 1
        entries.append((rel, sha256_file(target)))
    content = format_manifest(entries)
    prev = parse_manifest(HOOKS_MANIFEST_EXPECTED) if HOOKS_MANIFEST_EXPECTED.is_file() else {}
    curr = dict(entries)
    changed = sorted(k for k in set(prev) | set(curr) if prev.get(k) != curr.get(k))
    HOOKS_MANIFEST_PKG.write_bytes(content.encode("utf-8"))
    if HOOKS_MANIFEST_EXPECTED.parent.is_dir():
        HOOKS_MANIFEST_EXPECTED.write_bytes(content.encode("utf-8"))
    print(f"REGENERATED: {len(entries)} entries, changed: {changed or ['none']}")
    return 0


def write_distribution_manifest() -> int:
    dist_files = collect_distribution_files()
    entries = [(p.relative_to(REPO_ROOT).as_posix(), sha256_file(p)) for p in dist_files]
    content = format_manifest(entries)
    DIST_MANIFEST_EXPECTED.parent.mkdir(parents=True, exist_ok=True)
    DIST_MANIFEST_EXPECTED.write_bytes(content.encode("utf-8"))
    print(f"Wrote distribution manifest ({len(entries)} entries) to {DIST_MANIFEST_EXPECTED}")
    return 0


def verify_manifests(fail_on_skip: bool, installed_copy: bool) -> bool:
    print("=== 4/4 Pinned SHA-256 manifests ===")
    ok = True

    if HOOKS_MANIFEST_EXPECTED.is_file() and HOOKS_MANIFEST_PKG.is_file():
        expected = parse_manifest(HOOKS_MANIFEST_EXPECTED)
        pkg = parse_manifest(HOOKS_MANIFEST_PKG)
        if expected != pkg:
            print("-> FAIL: skills/orion/scripts/hooks.sha256 differs from tests/hooks.sha256.expected")
            ok = False
        mismatches = 0
        for rel, exp_hash in expected.items():
            target = REPO_ROOT / rel
            if not target.is_file():
                print(f"{rel}: MISSING")
                mismatches += 1
                continue
            act_hash = sha256_file(target)
            if act_hash != exp_hash:
                print(f"{rel}: MISMATCH")
                print(f"    expected sha256:{exp_hash}")
                print(f"    actual   sha256:{act_hash}")
                mismatches += 1
        if mismatches:
            print(f"-> FAIL ({mismatches} of {len(expected)} pinned files differ from tests/hooks.sha256.expected)")
            print("-> the guard implementation changed; a second reviewer must approve the regenerated manifest (see .github/CODEOWNERS)")
            ok = False
        else:
            print(f"Control-plane hooks manifest: PASS ({len(expected)} pinned files match)")
    elif installed_copy and HOOKS_MANIFEST_PKG.is_file():
        # E-07: in an installed copy (e.g. ~/.claude), verify every installed control-plane
        # file against scripts/hooks.sha256; source-tree-only paths (integrations/*) are N/A.
        pkg = parse_manifest(HOOKS_MANIFEST_PKG)
        checked = 0
        skipped_src = 0
        mismatches = 0
        for rel, exp_hash in pkg.items():
            target = REPO_ROOT / rel
            if not target.is_file():
                if rel.startswith("integrations/"):
                    skipped_src += 1
                    continue
                print(f"{rel}: MISSING")
                mismatches += 1
                continue
            checked += 1
            act_hash = sha256_file(target)
            if act_hash != exp_hash:
                print(f"{rel}: MISMATCH")
                print(f"    expected sha256:{exp_hash}")
                print(f"    actual   sha256:{act_hash}")
                mismatches += 1
        if mismatches or checked == 0:
            print(f"-> FAIL (installed-copy hooks manifest: checked={checked}, mismatches={mismatches})")
            ok = False
        else:
            print(f"Control-plane hooks manifest (installed-copy): PASS ({checked} installed files match, {skipped_src} source-tree-only skipped)")
    elif fail_on_skip:
        print("-> FAIL (hooks manifest missing — pass --installed-copy or --allow-skipped only for non-source installs)")
        ok = False
    else:
        print("Control-plane hooks manifest: SKIP (--allow-skipped)")

    dist_files = collect_distribution_files()
    actual_dist = {p.relative_to(REPO_ROOT).as_posix(): sha256_file(p) for p in dist_files}
    if DIST_MANIFEST_EXPECTED.is_file():
        expected_dist = parse_manifest(DIST_MANIFEST_EXPECTED)
        added = sorted(set(actual_dist) - set(expected_dist))
        removed = sorted(set(expected_dist) - set(actual_dist))
        changed = sorted(k for k in set(actual_dist) & set(expected_dist) if actual_dist[k] != expected_dist[k])
        if added or removed or changed:
            print(f"-> FAIL: distribution manifest mismatch (added={len(added)}, removed={len(removed)}, changed={len(changed)})")
            if added:
                print(f"    added  : {added[:10]}")
            if removed:
                print(f"    removed: {removed[:10]}")
            if changed:
                print(f"    changed: {changed[:10]}")
            ok = False
        else:
            print(f"Distribution manifest: PASS ({len(expected_dist)} exact files match)")
    elif fail_on_skip:
        print("-> FAIL (tests/distribution-files.sha256.expected missing — pass --installed-copy or --allow-skipped for non-source installs)")
        ok = False
    else:
        print(f"Distribution manifest: SKIP (inventoried {len(dist_files)} files; no pinned manifest)")

    print(f"-> {'PASS' if ok else 'FAIL'}\n")
    return ok


def run_step(title: str, cmd: list[str], fail_on_zero_tests: bool = False) -> bool:
    print(f"=== {title} ===")
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, capture_output=fail_on_zero_tests, text=fail_on_zero_tests)
    if fail_on_zero_tests:
        if proc.stdout:
            print(proc.stdout, end="")
        if proc.stderr:
            print(proc.stderr, end="", file=sys.stderr)
        combined = f"{proc.stdout or ''}\n{proc.stderr or ''}"
        if "Ran 0 tests" in combined:
            print("-> FAIL (0 tests discovered/executed in tests/)\n")
            return False
    ok = proc.returncode == 0
    print(f"-> {'PASS' if ok else 'FAIL'} (exit {proc.returncode})\n")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify ORION release readiness (fail-closed by default).")
    parser.add_argument("--strict", action="store_true", help="Pass --strict to orion-selfcheck.py")
    parser.add_argument("--check-host-paths", action="store_true", help="Pass --check-host-paths to orion-selfcheck.py")
    parser.add_argument("--require-repo-tests", action="store_true", help="Deprecated alias (now the default fail-closed behavior)")
    parser.add_argument("--allow-skipped", action="store_true", help="Allow skipped repo-root tests/manifests instead of failing")
    parser.add_argument("--installed-copy", action="store_true", help="Verify an installed copy (e.g. ~/.claude) without repo-root tests/")
    parser.add_argument("--write-hooks-manifest", action="store_true", help="Regenerate pinned control-plane hooks SHA-256 manifest")
    parser.add_argument("--write-distribution-manifest", action="store_true", help="Regenerate exact distribution file-set SHA-256 manifest")
    parser.add_argument("--write-manifest", type=Path, help="Write ad-hoc SHA-256 manifest to this path")
    args = parser.parse_args()

    fail_on_skip = not (args.allow_skipped or args.installed_copy)

    if args.write_hooks_manifest:
        rc = write_hooks_manifest()
        if rc != 0:
            return rc
        if not args.write_distribution_manifest:
            return 0
    if args.write_distribution_manifest:
        return write_distribution_manifest()

    selfcheck_cmd = [sys.executable, "-B", str(ORION_ROOT / "scripts" / "orion-selfcheck.py")]
    if args.strict:
        selfcheck_cmd.append("--strict")
    if args.check_host_paths:
        selfcheck_cmd.append("--check-host-paths")

    ok_self = run_step("1/4 Structural self-check", selfcheck_cmd)

    repo_tests = REPO_ROOT / "tests"
    if repo_tests.is_dir():
        ok_hooks = run_step(
            "2/4 Repo-root guard vectors (outside the distribution)",
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(repo_tests), "-p", "test_*.py", "-v"],
            fail_on_zero_tests=fail_on_skip,
        )
    elif fail_on_skip:
        print("=== 2/4 Repo-root guard vectors ===\n-> FAIL (repo-root tests/ missing — fail-closed default; use --installed-copy for installed trees)\n")
        ok_hooks = False
    else:
        print("=== 2/4 Repo-root guard vectors ===\n-> SKIP (installed copy / --allow-skipped)\n")
        ok_hooks = True

    print("=== 3/4 SKILL.md token budget ===")
    skill_bytes = (ORION_ROOT / "SKILL.md").stat().st_size
    est_tokens = skill_bytes // 4
    ok_budget = skill_bytes <= SKILL_MD_MAX_BYTES
    print(f"SKILL.md: {skill_bytes} bytes (~{est_tokens} est. tokens), limit {SKILL_MD_MAX_BYTES} bytes")
    print(f"-> {'PASS' if ok_budget else 'FAIL'}\n")

    ok_manifests = verify_manifests(fail_on_skip=fail_on_skip, installed_copy=args.installed_copy)

    dist_files = collect_distribution_files()
    print(f"Distribution files inventoried: {len(dist_files)}")

    if args.write_manifest:
        lines = [f"{sha256_file(p)}  {p.relative_to(REPO_ROOT).as_posix()}" for p in dist_files]
        args.write_manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"Wrote SHA-256 manifest ({len(lines)} entries) to {args.write_manifest}")

    overall = ok_self and ok_hooks and ok_budget and ok_manifests
    print(f"RELEASE VERIFICATION: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
