#!/usr/bin/env python3
"""Repo-wide scanner for secrets, personal paths, and stray non-requested scripts."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import conftest_paths

SCAN_ROOTS = ("skills", "agents", "integrations", "tests")
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".ps1", ".sh", ".txt"}

SECRET_PATTERNS = (
    ("openai_like_key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("github_pat", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("aws_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key_header", re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")),
    ("anthropic_token_literal", re.compile(r"ANTHROPIC_AUTH_TOKEN\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{20,}")),
)
PERSONAL_PATH_PATS = (
    re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+([A-Za-z0-9._-]+)"),
    re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/([A-Za-z0-9._-]+)(?=/|\b)"),
)
ALLOWED_USER_PLACEHOLDERS = {"<user>", "user", "example", "alice", "bob", "..."}
STRAY_SCRIPT_PATS = (
    ("CJK", re.compile(r"[\u4e00-\u9fff]+")),
    ("Hangul", re.compile(r"[\uac00-\ud7af]+")),
    ("Kana", re.compile(r"[\u3040-\u30ff]+")),
    ("Cyrillic", re.compile(r"[\u0400-\u04ff]+")),
    ("Arabic", re.compile(r"[\u0600-\u06ff]+")),
    ("ReplacementChar", re.compile(r"\ufffd+")),
)


def main() -> int:
    findings: list[str] = []
    scanned = 0
    for root_name in SCAN_ROOTS:
        root = conftest_paths.REPO_ROOT / root_name
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
                continue
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            rel = path.relative_to(conftest_paths.REPO_ROOT).as_posix()
            text = path.read_text(encoding="utf-8", errors="replace")
            scanned += 1

            for label, pat in SECRET_PATTERNS:
                if pat.search(text):
                    findings.append(f"SECRET[{label}]: {rel}")
            for pat in PERSONAL_PATH_PATS:
                for m in pat.finditer(text):
                    if m.group(1).lower() not in ALLOWED_USER_PLACEHOLDERS:
                        findings.append(f"PERSONAL_PATH: {rel} -> {m.group(0)}")
            if path.suffix.lower() == ".md":
                for label, pat in STRAY_SCRIPT_PATS:
                    found = pat.findall(text)
                    if found:
                        findings.append(f"STRAY_SCRIPT[{label}]: {rel} ({len(found)} token(s))")

    print(f"Repo-wide scan complete: {scanned} file(s) scanned, {len(findings)} finding(s).")
    for item in findings:
        print(f"  FAIL {item}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
