#!/usr/bin/env python3
"""Verify pinned SHA-256 manifests for control plane and distribution (SR-04)."""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

import conftest_paths


TEXT_SUFFIXES = {".md", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".txt", ".toml", ".cfg", ".ini", ".csv"}


def sha256_file(path: Path) -> str:
    data = path.read_bytes()
    # Normalize CRLF -> LF for text files so hashes match on Windows and Linux CI.
    if path.suffix.lower() in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def parse_manifest(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        entries[rel] = digest
    return entries


class TestHooksAndDistributionManifest(unittest.TestCase):
    def test_hooks_manifest_matches_pinned_expected(self) -> None:
        expected_path = conftest_paths.REPO_ROOT / "tests" / "hooks.sha256.expected"
        pkg_path = conftest_paths.REPO_ROOT / "skills" / "orion" / "scripts" / "hooks.sha256"
        self.assertTrue(expected_path.is_file(), "tests/hooks.sha256.expected missing")
        self.assertTrue(pkg_path.is_file(), "skills/orion/scripts/hooks.sha256 missing")

        expected = parse_manifest(expected_path)
        pkg = parse_manifest(pkg_path)
        self.assertEqual(expected, pkg, "Package hooks.sha256 diverges from tests/hooks.sha256.expected")

        for rel, digest in expected.items():
            target = conftest_paths.REPO_ROOT / rel
            self.assertTrue(target.is_file(), f"Pinned control-plane file missing: {rel}")
            actual = sha256_file(target)
            self.assertEqual(actual, digest, f"SHA-256 mismatch on {rel}: expected {digest}, actual {actual}")

    def test_distribution_manifest_exact(self) -> None:
        manifest_path = conftest_paths.REPO_ROOT / "tests" / "distribution-files.sha256.expected"
        self.assertTrue(manifest_path.is_file(), "tests/distribution-files.sha256.expected missing")
        expected = parse_manifest(manifest_path)

        actual_files: dict[str, str] = {}
        for base in (conftest_paths.REPO_ROOT / "skills", conftest_paths.REPO_ROOT / "agents"):
            for p in sorted(base.rglob("*")):
                if not p.is_file():
                    continue
                if ".git" in p.parts or "__pycache__" in p.parts or p.suffix == ".pyc":
                    continue
                rel = p.relative_to(conftest_paths.REPO_ROOT).as_posix()
                actual_files[rel] = sha256_file(p)

        self.assertEqual(set(actual_files.keys()), set(expected.keys()), "Distribution file set mismatch")
        for rel, digest in expected.items():
            self.assertEqual(actual_files[rel], digest, f"Distribution digest mismatch: {rel}")


if __name__ == "__main__":
    unittest.main()
