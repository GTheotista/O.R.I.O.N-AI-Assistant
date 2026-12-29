#!/usr/bin/env python3
"""Tests for presentation-drafting/scripts/verify_deck.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import conftest_paths

VERIFY_DECK = conftest_paths.REPO_ROOT / "skills" / "presentation-drafting" / "scripts" / "verify_deck.py"

GOLDEN_SPEC = """# Deck Spec
contrast_pair: #111827 on #FFFFFF

### Slide 1 - Q4 Retention Review
- type: title

### Slide 2 - Churn rose 4.1 pp to 11.3% in Q4 across SMB
- type: chart
- claims: [C-001]
- evidence: [ptr:sql:queries/churn.sql#L88;run=2026-12-01]
"""

GOLDEN_LEDGER = """# Ledger
| Claim ID | Slide | Claim | Value | Label | Pointer |
| C-001 | 2 | Churn rose 4.1 pp | 11.3% | MEASURED | ptr:sql:queries/churn.sql#L88;run=2026-12-01 |
"""

BAD_SPEC = """# Deck Spec
contrast_pair: #CCCCCC on #FFFFFF

### Slide 1 - Summary
- type: chart
- placeholder: [[TBD: missing churn figure]]
"""


class TestVerifyDeck(unittest.TestCase):
    def _run(self, spec: str, ledger: str, tier: str = "decision") -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            sp = Path(tmp) / "deck-spec.md"
            lp = Path(tmp) / "traceability-ledger.md"
            sp.write_text(spec, encoding="utf-8")
            lp.write_text(ledger, encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", str(VERIFY_DECK), "--spec", str(sp), "--ledger", str(lp), "--tier", tier],
                capture_output=True,
                text=True,
            )

    def test_golden_passes(self) -> None:
        proc = self._run(GOLDEN_SPEC, GOLDEN_LEDGER)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("[PASS] titles.action_titles", proc.stdout)
        self.assertIn("[PASS] contrast.legible", proc.stdout)

    def test_seeded_defects_fail(self) -> None:
        proc = self._run(BAD_SPEC, "# Empty ledger\n")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("[FAIL] titles.action_titles", proc.stdout)
        self.assertIn("[FAIL] gap.marker", proc.stdout)
        self.assertIn("[FAIL] contrast.legible", proc.stdout)


if __name__ == "__main__":
    unittest.main()
