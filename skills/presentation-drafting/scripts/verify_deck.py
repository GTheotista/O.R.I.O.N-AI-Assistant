#!/usr/bin/env python3
"""Offline deterministic checker for presentation-drafting artifacts.

Validates deck-spec.md, traceability-ledger.md, and optional rendered .pptx
against mandatory content and visual-design gates (action titles, slide budget,
TBD gap tracking, pointer coverage, tokens, contrast, aspect ratio).
Pure standard library for markdown checks; uses python-pptx when installed for
.pptx inspection (reports NOT VERIFIED when unavailable, never PASS).

Exit codes:
    0  all evaluated checks passed
    1  one or more checks failed
    2  usage error
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

VAGUE_TITLES = {
    "analysis", "key findings", "findings", "results", "insights",
    "overview", "next steps", "summary", "agenda", "appendix", "background",
}
VAGUE_QUANTIFIERS = re.compile(r"\b(?:significant|dramatic|huge|game-changing|unprecedented)\b", re.I)
TBD_RE = re.compile(r"\[\[TBD:[^\]]+\]\]")
SLIDE_HEAD_RE = re.compile(r"^###\s+Slide\s+(\d+)\s*[-—]\s*(.+?)\s*$", re.M)
PTR_RE = re.compile(r"\bptr:(?:sql|file|dataset|url|doc|manual):[^\s|]+")
TIER_CAPS = {"briefing": 5, "decision": 10, "review": 20, "deep-dive": 35}


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def _lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = _relative_luminance(fg), _relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_markdown_deck(spec_path: Path, ledger_path: Path | None, tier: str) -> list[tuple[str, str, str]]:
    results: list[tuple[str, str, str]] = []
    spec = spec_path.read_text(encoding="utf-8")
    ledger = ledger_path.read_text(encoding="utf-8") if (ledger_path and ledger_path.is_file()) else ""

    slides = list(SLIDE_HEAD_RE.finditer(spec))
    if not slides:
        results.append(("deck.slides_parsed", "FAIL", "No '### Slide N - <title>' headings found"))
        return results

    content_slides = 0
    bad_titles: list[str] = []
    missing_source: list[str] = []
    tbd_found: list[str] = TBD_RE.findall(spec)

    for idx, m in enumerate(slides):
        num = m.group(1)
        title = m.group(2).strip()
        end = slides[idx + 1].start() if idx + 1 < len(slides) else len(spec)
        block = spec[m.end():end]
        is_appendix = bool(re.search(r"^- type:\s*appendix\b", block, re.M))
        is_title = bool(re.search(r"^- type:\s*title\b", block, re.M))
        if not is_appendix and not is_title:
            content_slides += 1
            if title.lower() in VAGUE_TITLES or len(title) > 90 or len(title.split()) > 14 or VAGUE_QUANTIFIERS.search(title):
                bad_titles.append(f"Slide {num}: '{title}'")
            if not (PTR_RE.search(block) or re.search(r"^- claims:\s*\[.+\]", block, re.M) or TBD_RE.search(block)):
                missing_source.append(f"Slide {num}")

    cap = TIER_CAPS[tier]
    results.append((
        "deck.budget",
        "PASS" if content_slides <= cap else "FAIL",
        f"{content_slides} content slide(s) vs tier '{tier}' cap {cap}",
    ))
    results.append((
        "titles.action_titles",
        "PASS" if not bad_titles else "FAIL",
        "all content slide titles valid" if not bad_titles else f"invalid titles: {bad_titles}",
    ))
    results.append((
        "source.present",
        "PASS" if not missing_source else "FAIL",
        "every content slide cites a claim/pointer/TBD" if not missing_source else f"missing source: {missing_source}",
    ))

    if ledger_path:
        untracked = [t for t in tbd_found if t not in ledger]
        results.append((
            "gap.marker",
            "PASS" if not untracked else "FAIL",
            "all TBD markers tracked in ledger" if not untracked else f"unflagged TBDs: {untracked}",
        ))
        has_ptrs = bool(PTR_RE.search(ledger))
        results.append((
            "ledger.pointers",
            "PASS" if (has_ptrs or tbd_found) else "FAIL",
            "ledger carries valid pointer(s)" if (has_ptrs or tbd_found) else "no ptr:<kind>:<locator> found in ledger",
        ))
    else:
        results.append(("gap.marker", "NOT VERIFIED", "no --ledger supplied"))
        results.append(("ledger.pointers", "NOT VERIFIED", "no --ledger supplied"))

    # Visual design token contrast check when declared in spec as fg/bg hex pairs.
    pairs = re.findall(r"contrast_pair:\s*(#[0-9A-Fa-f]{6})\s+on\s+(#[0-9A-Fa-f]{6})", spec)
    if pairs:
        low = [f"{fg} on {bg} ({contrast_ratio(fg, bg):.2f}:1)" for fg, bg in pairs if contrast_ratio(fg, bg) < 4.5]
        results.append((
            "contrast.legible",
            "PASS" if not low else "FAIL",
            f"{len(pairs)} pair(s) >= 4.5:1" if not low else f"low contrast: {low}",
        ))
    else:
        results.append(("contrast.legible", "NOT VERIFIED", "no contrast_pair entries declared in spec"))

    return results


def check_pptx(pptx_path: Path) -> list[tuple[str, str, str]]:
    if not pptx_path.is_file():
        return [("deck.pptx_exists", "FAIL", f"missing file: {pptx_path}")]
    try:
        from pptx import Presentation  # type: ignore
    except ImportError:
        return [("deck.pptx_inspect", "NOT VERIFIED", "python-pptx not installed in active Python")]

    prs = Presentation(str(pptx_path))
    ratio = prs.slide_width / prs.slide_height if prs.slide_height else 0.0
    is_16_9 = abs(ratio - (16.0 / 9.0)) < 0.05
    fonts = set()
    sizes = set()
    overflow: list[str] = []
    for s_idx, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            if shape.left < 0 or shape.top < 0 or (shape.left + shape.width) > prs.slide_width * 1.02 or (shape.top + shape.height) > prs.slide_height * 1.02:
                overflow.append(f"Slide {s_idx}: {shape.name}")
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    for r in p.runs:
                        if r.font.name:
                            fonts.add(r.font.name)
                        if r.font.size:
                            sizes.add(round(r.font.size.pt, 1))
    return [
        ("deck.aspect", "PASS" if is_16_9 else "FAIL", f"ratio={ratio:.3f} (expected ~1.778 for 16:9)"),
        ("text.overflow", "PASS" if not overflow else "FAIL", "all shapes within slide bounds" if not overflow else f"out-of-bounds: {overflow}"),
        ("type.scale", "PASS" if len(sizes) <= 3 and len(fonts) <= 1 else "FAIL", f"fonts={sorted(fonts)}, sizes_pt={sorted(sizes)}"),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify presentation-drafting deck artifacts.")
    parser.add_argument("--spec", type=Path, required=True, help="Path to deck-spec.md")
    parser.add_argument("--ledger", type=Path, help="Path to traceability-ledger.md")
    parser.add_argument("--pptx", type=Path, help="Optional path to rendered deck.pptx")
    parser.add_argument("--tier", choices=tuple(TIER_CAPS), default="decision", help="Slide budget tier")
    args = parser.parse_args()

    if not args.spec.is_file():
        print(f"ERROR: spec not found: {args.spec}", file=sys.stderr)
        return 2

    results = check_markdown_deck(args.spec, args.ledger, args.tier)
    if args.pptx:
        results.extend(check_pptx(args.pptx))
    else:
        results.append(("deck.aspect", "NOT VERIFIED", "no --pptx supplied"))

    failed = False
    for name, status, detail in results:
        print(f"[{status}] {name}: {detail}")
        if status == "FAIL":
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
