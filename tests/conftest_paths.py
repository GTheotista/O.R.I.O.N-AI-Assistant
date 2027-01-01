"""Locate the repository root and expose ORION guard hook modules."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "skills" / "orion").is_dir() and (parent / ".git").exists():
            return parent
    try:
        top = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(here.parent),
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if top:
            return Path(top).resolve()
    except (OSError, subprocess.CalledProcessError):
        pass
    for parent in here.parents:
        if (parent / "skills" / "orion").is_dir():
            return parent
    raise RuntimeError("Could not locate ORION repository root.")


REPO_ROOT = find_repo_root()
HOOKS_DIR = REPO_ROOT / "skills" / "orion" / "scripts" / "hooks"
AG_GUARD_DIR = REPO_ROOT / "integrations" / "antigravity" / "scripts"
VECTORS_DIR = REPO_ROOT / "tests" / "vectors"

if str(HOOKS_DIR) not in sys.path:
    sys.path.insert(0, str(HOOKS_DIR))
if str(AG_GUARD_DIR) not in sys.path:
    sys.path.insert(0, str(AG_GUARD_DIR))
