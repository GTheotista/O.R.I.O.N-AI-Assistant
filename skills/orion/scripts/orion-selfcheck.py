#!/usr/bin/env python3
"""ORION structural self-check.

Validates the ORION installation: skill and agent inventory, frontmatter,
internal links, count claims, workflow consistency between the master skill and
its reference, reference and template reachability, agent contracts, and
hygiene scans (secrets, personal paths, no-legacy-branding).

This is a STATIC check. It validates the structural invariants listed above. It
cannot prove that any behaviour occurred. Behavioural claims require the
scenarios in references/behavioral-test-plan.md to be executed in a real
Claude Code session.

Usage:
    python scripts/orion-selfcheck.py            # summary
    python scripts/orion-selfcheck.py --verbose  # one line per check

Exit code 0 = every check passed. Exit code 1 = at least one check failed.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

ORION_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = Path(os.environ.get("ORION_SKILLS_DIR", ORION_ROOT.parent)).resolve()
AGENTS_DIR = Path(os.environ.get("ORION_AGENTS_DIR", SKILLS_DIR.parent / "agents")).resolve()

EXPECTED_SKILLS = 38
EXPECTED_AGENTS = 14
EXPECTED_REFERENCES = 32
EXPECTED_TEMPLATES = 10
EXPECTED_COMMAND_CENTER = 4
EXPECTED_NON_ORION_SKILLS = 37

OWNED_SKILL_NAMES = (
    "agent-dispatch",
    "agent-workflow-diagnostics",
    "ai-agent-and-mcp",
    "ai-rag-and-eval",
    "api-and-contract-governance",
    "architecture-decision-records",
    "architecture-diagrams",
    "architecture-quality-review",
    "ba-kpi-and-sql-analytics",
    "ba-storytelling-and-specs",
    "blueprint-design-and-specification",
    "claude-api-error-triage",
    "claude-code-auth",
    "cloud-deploy-and-release",
    "code-review-cycle",
    "context-and-token-budget",
    "de-pipeline-and-dq",
    "ds-eda-and-statistics",
    "git-workflow",
    "graphify-project-mapping",
    "karpathy-engineering-principles",
    "llm-request-efficiency",
    "ml-experiment-lifecycle",
    "orion",
    "plan-and-execute",
    "presentation-drafting",
    "project-document-intelligence",
    "requirements-traceability-and-validation",
    "security-review",
    "solution-architecture",
    "sre-and-reliability-engineering",
    "systematic-debugging",
    "technical-feasibility-and-poc",
    "test-driven-development",
    "test-strategy-and-automation",
    "threat-modeling-and-security-architecture",
    "verification-before-completion",
    "writing-skills",
)

OWNED_AGENT_NAMES = (
    "ai-engineer",
    "business-analyst",
    "data-engineer",
    "data-scientist",
    "git-release-manager",
    "ml-engineer",
    "orion-orchestrator",
    "platform-engineer",
    "qa-architect",
    "quality-reviewer",
    "research-analyst",
    "security-architect",
    "software-engineer",
    "solution-architect",
)

CANONICAL_GATE_VALUES = (
    "NOT REQUIRED",
    "NOT REQUESTED",
    "PENDING",
    "CONFIRMED",
    "REVISE",
    "APPROVED",
    "REVISION_REQUIRED",
    "GRANTED",
    "REFUSED",
)

REPO_ROOT = SKILLS_DIR.parent
INTEGRATIONS_AG_DIR = REPO_ROOT / "integrations" / "antigravity"

CANONICAL_WORKFLOW = [
    "Understand",
    "Consult",
    "Confirm",
    "Plan",
    "Approve",
    "Execute",
    "Verify",
    "Deliver",
]

results: list[tuple[str, str, str]] = []

STRICT = "--strict" in sys.argv
CHECK_HOST_PATHS = "--check-host-paths" in sys.argv

# The canonical task-packet fields are NOT hard-coded here: they are read from
# references/agent-delegation-contract.md §Task packet at check time, so the
# assertion follows the owner instead of a copy of it.
CONTRACT_PATH = ORION_ROOT / "references" / "agent-delegation-contract.md"

# The credential rule as owned by references/permission-security.md rule 4.
CREDENTIAL_VERBS = ("read", "print", "echo", "copy", "stage", "commit", "transmit")


def norm_text(text: str) -> str:
    """Lowercase and collapse every non-alphanumeric run to a single space."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def canonical_packet_fields() -> list[str]:
    """The canonical task-packet fields, read from the owner file.

    Returns the raw bullet items of `## Task packet`. An empty list means the
    owner file could not be read, and the caller must not silently pass.
    """
    if not CONTRACT_PATH.is_file():
        return []
    text = CONTRACT_PATH.read_text(encoding="utf-8")
    m = re.search(r"^## Task packet\s*$", text, flags=re.M)
    if not m:
        return []
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, flags=re.M)
    body = rest[: nxt.start()] if nxt else rest
    return [ln.strip()[2:].strip() for ln in body.splitlines() if ln.strip().startswith("- ")]


def canonical_packet_tokens() -> list[str]:
    """One distinctive token per canonical field — its longest word."""
    out = []
    for field in canonical_packet_fields():
        words = norm_text(field).split()
        if words:
            out.append(max(words, key=len))
    return out


def record(name: str, ok: bool, evidence: str) -> None:
    results.append((name, "PASS" if ok else "FAIL", evidence))


def record_advisory(name: str, ok: bool, evidence: str) -> None:
    """A check that warns by default and fails the run under --strict.

    Used for a newly added check, and for a check whose result depends on the
    host machine (e.g. `~/.claude` paths a CI runner cannot resolve).

    Plan §5 risk mitigation — "check baru punya 2 mode: warn (default) dan
    --strict (rilis)". A false positive in a new check must not block a phase,
    but it must block a release build.
    """
    results.append((name, "PASS" if ok else ("FAIL" if STRICT else "WARN"), evidence))


def md_section(text: str, heading: str) -> str:
    """Return the body of a markdown section, up to the next level-2 heading."""
    start = text.find(heading)
    if start == -1:
        return ""
    rest = text[start + len(heading):]
    nxt = rest.find("\n## ")
    return rest if nxt == -1 else rest[:nxt]


def note(name: str, status: str, evidence: str) -> None:
    results.append((name, status, evidence))


def frontmatter(text: str) -> dict[str, str] | None:
    """Parse a minimal YAML frontmatter block into a flat dict."""
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end]
    out: dict[str, str] = {}
    for line in block.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def norm_list(text: str) -> list[str]:
    parts = re.split(r"[→,]", text)
    return [p.strip() for p in parts if p.strip()]


# ---------------------------------------------------------------- inventory --

def check_inventory() -> None:
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    present_skills = {d.name for d in skill_dirs}
    missing_owned_skills = [n for n in OWNED_SKILL_NAMES if n not in present_skills]
    unowned_skills = sorted(present_skills - set(OWNED_SKILL_NAMES))
    readme_text = ""
    readme_file = ORION_ROOT / "README.md"
    if readme_file.is_file():
        readme_text = readme_file.read_text(encoding="utf-8")

    def readme_count(label):
        """Return the integer in the README inventory row whose first cell is `label`."""
        for line in readme_text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] == label:
                digits = "".join(ch for ch in cells[1] if ch.isdigit())
                return int(digits) if digits else None
        return None

    record(
        "inventory.owned_names_match_constants",
        len(OWNED_SKILL_NAMES) == EXPECTED_SKILLS and len(OWNED_AGENT_NAMES) == EXPECTED_AGENTS,
        f"OWNED_SKILL_NAMES={len(OWNED_SKILL_NAMES)} (expected {EXPECTED_SKILLS}), OWNED_AGENT_NAMES={len(OWNED_AGENT_NAMES)} (expected {EXPECTED_AGENTS})",
    )

    readme_skills = readme_count("Global skill directories (including ORION)")
    record(
        "inventory.skills",
        not missing_owned_skills and len(OWNED_SKILL_NAMES) == EXPECTED_SKILLS and readme_skills == EXPECTED_SKILLS,
        f"missing owned skill(s): {missing_owned_skills}; README states {readme_skills}"
        if missing_owned_skills
        else f"{len(OWNED_SKILL_NAMES)} owned skill directories present (expected {EXPECTED_SKILLS}); README states {readme_skills}",
    )

    record(
        "inventory.unowned_skills_tolerated",
        True,
        f"{len(unowned_skills)} non-ORION skill dir(s) tolerated: {unowned_skills}" if unowned_skills else "no third-party skill dirs present",
    )

    agent_files = sorted(AGENTS_DIR.glob("*.md")) if AGENTS_DIR.is_dir() else []
    if not agent_files:
        note("inventory.agents", "SKIP", f"no agent directory at {AGENTS_DIR}")
    else:
        present_agents = {f.stem for f in agent_files}
        missing_owned_agents = [n for n in OWNED_AGENT_NAMES if n not in present_agents]
        readme_agents = readme_count("Global agent definitions")
        record(
            "inventory.agents",
            not missing_owned_agents and len(OWNED_AGENT_NAMES) == EXPECTED_AGENTS and readme_agents == EXPECTED_AGENTS,
            f"missing owned agent(s): {missing_owned_agents}; README states {readme_agents}"
            if missing_owned_agents
            else f"{len(OWNED_AGENT_NAMES)} owned agent files present (expected {EXPECTED_AGENTS}); README states {readme_agents}",
        )

    refs = sorted((ORION_ROOT / "references").rglob("*.md"))
    record(
        "inventory.references",
        len(refs) == EXPECTED_REFERENCES,
        f"{len(refs)} reference files found (expected {EXPECTED_REFERENCES})",
    )

    tmpls = sorted((ORION_ROOT / "templates").glob("*.md"))
    record(
        "inventory.templates",
        len(tmpls) == EXPECTED_TEMPLATES,
        f"{len(tmpls)} template files found (expected {EXPECTED_TEMPLATES})",
    )

    cc = sorted((ORION_ROOT / "references" / "command-center").glob("*.md"))
    record(
        "inventory.command_center",
        len(cc) == EXPECTED_COMMAND_CENTER,
        f"{len(cc)} command-center template files found (expected {EXPECTED_COMMAND_CENTER})",
    )


# -------------------------------------------------------------- frontmatter --

def check_frontmatter() -> None:
    bad: list[str] = []
    for d in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
        fm = frontmatter((d / "SKILL.md").read_text(encoding="utf-8"))
        if fm is None:
            bad.append(f"{d.name}: malformed frontmatter")
            continue
        if fm.get("name") != d.name:
            bad.append(f"{d.name}: name={fm.get('name')!r}")
        if not fm.get("description"):
            bad.append(f"{d.name}: missing description")
    record("frontmatter.skills", not bad, f"{len(bad)} problem(s): {bad}" if bad else "all skill frontmatter valid")

    bad = []
    for f in sorted(AGENTS_DIR.glob("*.md")) if AGENTS_DIR.is_dir() else []:
        fm = frontmatter(f.read_text(encoding="utf-8"))
        if fm is None:
            bad.append(f"{f.name}: malformed frontmatter")
            continue
        if fm.get("name") != f.stem:
            bad.append(f"{f.name}: name={fm.get('name')!r}")
        if not fm.get("description"):
            bad.append(f"{f.name}: missing description")
    record("frontmatter.agents", not bad, f"{len(bad)} problem(s): {bad}" if bad else "all agent frontmatter valid")


# ------------------------------------------------------------------- links --

PATH_RE = re.compile(r"`((?:\.\./)?(?:references|templates|scripts)/[A-Za-z0-9._/-]+\.(?:md|py))`|`(README\.md)`")


def check_links() -> None:
    broken: list[str] = []
    checked = 0
    for md in sorted(ORION_ROOT.rglob("*.md")):
        for m in PATH_RE.finditer(md.read_text(encoding="utf-8")):
            target = m.group(1) or m.group(2)
            checked += 1
            if target.startswith("../"):
                resolved = (md.parent / target).resolve()
            else:
                resolved = (ORION_ROOT / target).resolve()
            if not resolved.exists():
                broken.append(f"{md.relative_to(ORION_ROOT)} -> {target}")
    record("links.internal", not broken, f"{checked} path references checked; broken: {broken}" if broken else f"{checked} path references resolve")

    tilde_broken: list[str] = []
    for md in sorted(ORION_ROOT.rglob("*.md")) + (sorted(AGENTS_DIR.glob("*.md")) if AGENTS_DIR.is_dir() else []):
        for m in re.finditer(r"`(~/\.claude/[A-Za-z0-9._/-]+)`", md.read_text(encoding="utf-8")):
            rel = m.group(1)[len("~/.claude/"):].rstrip("/")
            target = Path.home() / ".claude" / rel if rel else Path.home() / ".claude"
            tilde_broken.append(f"{md.name} -> {m.group(1)} -> {'OK' if target.exists() else 'MISSING'}")
    missing_home = [t for t in tilde_broken if t.endswith("MISSING")]
    if CHECK_HOST_PATHS:
        record(
            "links.home_paths",
            not missing_home,
            f"{len(tilde_broken)} home-relative path(s) checked; missing: {missing_home}" if missing_home else f"{len(tilde_broken)} home-relative paths resolve",
        )
    else:
        note(
            "links.home_paths",
            "PASS" if not missing_home else "WARN",
            f"{len(tilde_broken)} home-relative path(s) checked (host-only; pass --check-host-paths to enforce); missing: {missing_home}"
            if missing_home
            else f"{len(tilde_broken)} home-relative paths resolve",
        )


# --------------------------------------------------------- workflow parity --

def check_workflow() -> None:
    skill = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    ref = (ORION_ROOT / "references" / "pctf-workflow.md").read_text(encoding="utf-8")

    m = re.search(r"Use \*\*(.+?)\*\*\.", skill)
    master = norm_list(m.group(1)) if m else []
    r = re.search(r"## Operating workflow — (.+)", ref)
    reference = norm_list(r.group(1)) if r else []

    record(
        "workflow.master_matches_canonical",
        master == CANONICAL_WORKFLOW,
        f"master = {master}",
    )
    record(
        "workflow.reference_matches_master",
        reference == master,
        f"reference = {reference} vs master = {master}",
    )

    headings = re.findall(r"^## (\d+)\. (.+)$", ref, re.M)
    expected = [
        ("1", "Understand"),
        ("2", "Consult"),
        ("3", "Confirm shared understanding"),
        ("4", "Plan"),
        ("5", "Approve"),
        ("6", "Execute"),
        ("7", "Verify"),
        ("8", "Deliver"),
    ]
    record(
        "workflow.stage_headings",
        headings == expected,
        f"headings = {headings}",
    )

    for token, label in (("Plan", "Plan"), ("Approve", "Approve"), ("Verify", "Verify")):
        record(
            f"workflow.stage_present.{token.lower()}",
            any(t == token for t in master),
            f"stage {label} present in master list",
        )


# ------------------------------------------------- reference reachability --

def check_reachability() -> None:
    skill = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    orphans: list[str] = []
    for p in sorted((ORION_ROOT / "references").rglob("*.md")):
        rel = p.relative_to(ORION_ROOT).as_posix()
        if rel not in skill:
            orphans.append(rel)
    record(
        "reachability.references",
        not orphans,
        f"unreachable from SKILL.md: {orphans}" if orphans else "every reference is reachable from SKILL.md",
    )

    orphans = []
    for p in sorted((ORION_ROOT / "templates").glob("*.md")):
        rel = f"templates/{p.name}"
        if rel not in skill:
            orphans.append(rel)
    record(
        "reachability.templates",
        not orphans,
        f"unreachable from SKILL.md: {orphans}" if orphans else "every template is reachable from SKILL.md",
    )


# -------------------------------------------------------------- count claims --

def check_count_claims() -> None:
    matrix = (ORION_ROOT / "references" / "skill-routing-matrix.md").read_text(encoding="utf-8")
    record(
        "claims.category_template_count",
        "other three command-center template files" in matrix and "other eight templates" not in matrix,
        "matrix states the correct number of remaining command-center template files",
    )
    number_words = {
        1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
        7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
    }
    expected_phrase = (
        f"templates/` directory holds "
        f"{number_words.get(EXPECTED_TEMPLATES, str(EXPECTED_TEMPLATES))} separate delivery artifacts"
    )
    record(
        "claims.separates_template_directories",
        expected_phrase in matrix,
        f"matrix distinguishes the 4 command-center template files from the {EXPECTED_TEMPLATES} delivery templates",
    )

    non_orion = [n for n in OWNED_SKILL_NAMES if n != "orion"]
    missing = [n for n in non_orion if n not in matrix]
    count_ok = len(non_orion) == EXPECTED_NON_ORION_SKILLS
    record(
        "claims.routing_matrix_covers_all_skills",
        not missing and count_ok,
        f"{len(non_orion)} non-ORION skills (expected {EXPECTED_NON_ORION_SKILLS}); missing from matrix: {missing}"
        if missing
        else (
            f"matrix lists every non-ORION skill; count is {len(non_orion)}, expected {EXPECTED_NON_ORION_SKILLS}"
            if not count_ok
            else f"matrix lists every non-ORION skill; count is {len(non_orion)}"
        ),
    )

    skill = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    missing = [n for n in non_orion if n not in skill]
    record(
        "claims.skill_md_covers_all_skills",
        not missing,
        f"missing from SKILL.md: {missing}" if missing else "SKILL.md mentions every non-ORION skill",
    )


# ------------------------------------------------------------------- UUC --

def check_uuc() -> None:
    skill = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    for step in ("**Understand**", "**Restate**", "**Confirm**", "**Wait**", "**Revise**", "**Proceed**"):
        record(f"uuc.step.{step.strip('*').lower()}", step in skill, f"{step} present")

    record(
        "uuc.carve_out_in_master",
        "never the checkpoint" in skill,
        "master states that process skills may shorten procedure but not the UUC",
    )

    carve = {
        "routing_matrix": (ORION_ROOT / "references" / "skill-routing-matrix.md", "never skips the Universal Understanding Checkpoint"),
        "karpathy": (SKILLS_DIR / "karpathy-engineering-principles" / "SKILL.md", "still applies to every request"),
        "adaptive_grill": (ORION_ROOT / "references" / "adaptive-grill.md", "never skips the Universal Understanding Checkpoint"),
    }
    for label, (path, needle) in carve.items():
        ok = path.is_file() and needle in path.read_text(encoding="utf-8")
        try:
            disp = path.relative_to(SKILLS_DIR).as_posix()
        except ValueError:
            disp = path.name
        record(f"uuc.carve_out.{label}", ok, f"{disp} contains the UUC carve-out")


# ------------------------------------------------------------ change control --

CHANGE_REQUEST_PARTS = ("## 1. Change", "## 2. Impact", "## 3. Options", "## 4. Explicit ask")
CHANGE_REQUEST_FIELDS = ("**Approver:**", "**Raised at:**", "**Status:**")
PROTOCOL_CHANGE_CONTROL = ("### Trigger", "### Required output", "### Exception")


def check_change_control() -> None:
    """The change-control rule must have a mandatory artifact, not only prose.

    A Change Request block exists, carries its four mandatory parts plus the
    approver/timestamp/status fields, and is owned by the execution protocol.
    """
    template = ORION_ROOT / "templates" / "change-request.md"
    protocol = ORION_ROOT / "references" / "execution-protocol.md"
    problems: list[str] = []

    if not template.is_file():
        problems.append("templates/change-request.md is missing")
    else:
        text = template.read_text(encoding="utf-8")
        missing = [part for part in CHANGE_REQUEST_PARTS if part not in text]
        if missing:
            problems.append(f"Change Request template missing mandatory parts: {missing}")
        missing_fields = [f for f in CHANGE_REQUEST_FIELDS if f not in text]
        if missing_fields:
            problems.append(f"Change Request template missing fields: {missing_fields}")

    if not protocol.is_file():
        problems.append("references/execution-protocol.md is missing")
    else:
        ptext = protocol.read_text(encoding="utf-8")
        missing_sections = [s for s in PROTOCOL_CHANGE_CONTROL if s not in ptext]
        if missing_sections:
            problems.append(f"execution protocol missing change-control subsections: {missing_sections}")
        if "change-request.md" not in ptext:
            problems.append("execution protocol does not point to templates/change-request.md")

    record(
        "change_control.required_artifacts",
        not problems,
        "; ".join(problems)
        if problems
        else (
            "Change Request template carries all four mandatory parts and approver/timestamp/status; "
            "execution protocol owns trigger, required output and exception"
        ),
    )

    # The Fase 1 placeholder must not survive: the Change Request status now uses the
    # canonical Gate vocabulary.
    stale = []
    for md in sorted(ORION_ROOT.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        if "Istilah status final ditetapkan di Fase 2" in text or "`REQUESTED` — one of `PENDING`" in text:
            stale.append(md.relative_to(ORION_ROOT).as_posix())
    record(
        "change_control.no_placeholder",
        not stale,
        f"placeholder status still present: {stale}" if stale else "no Fase 1 placeholder status remains in the package",
    )

    # SR-13d: verify exact 9 canonical Gate namespace values in both owner and change-request template.
    op_path = ORION_ROOT / "references" / "operating-principles.md"
    op_text = op_path.read_text(encoding="utf-8") if op_path.is_file() else ""
    gate_row = next((ln for ln in op_text.splitlines() if ln.startswith("| **Gate**")), "")
    gate_cells = [c.strip() for c in gate_row.strip().strip("|").split("|")]
    owner_gates = re.findall(r"`([^`]+)`", gate_cells[1]) if len(gate_cells) >= 2 else []
    cr_text = template.read_text(encoding="utf-8") if template.is_file() else ""
    cr_bad = []
    if tuple(owner_gates) != CANONICAL_GATE_VALUES:
        cr_bad.append(f"owner Gate values={owner_gates}")
    if "GRANTED WITH CONDITIONS" in cr_text:
        cr_bad.append("change-request.md still lists non-canonical 'GRANTED WITH CONDITIONS'")
    for g in CANONICAL_GATE_VALUES:
        if f"`{g}`" not in cr_text:
            cr_bad.append(f"change-request.md missing Gate value `{g}`")
    record(
        "change_control.gate_namespace_count",
        not cr_bad,
        "; ".join(cr_bad) if cr_bad else f"owner and change-request.md align on all {len(CANONICAL_GATE_VALUES)} canonical Gate values",
    )


# --------------------------------------------------- canonical vocabulary --

CANONICAL_VOCAB_HEADINGS = ("## Status vocabulary — canonical", "## Severity scale — canonical")
CANONICAL_NAMESPACES = ("**Work**", "**Gate**", "**Behavioural**", "**Evidence**", "**Decision**")
CANONICAL_SEVERITIES = ("| `P0` |", "| `P1` |", "| `P2` |", "| `P3` |")

# Files that still define their own status set and belong to another phase.
# Each entry is a recorded carry-over; the reason is printed with the check result.
KNOWN_VOCAB_DEBT = {
    "references/decision-register.md": "Fase 5 — pointer to the canonical owner pending (ledger §7 item 10)",
}

VOCAB_HEADING_RE = re.compile(
    r"^#{2,4}\s+(?=[^#\n]*\b(?:status vocabulary|severity scale|status definitions|statuses)\b)[^\n]*$",
    re.I | re.M,
)


def check_canonical_vocabulary() -> None:
    """One owner for the status vocabulary and the severity scale.

    The owner must actually carry the namespaces and the severity rows, and no
    other file may define a competing set unless it points back at the owner,
    declares an extension, or is a recorded carry-over owned by another phase.
    """
    owner = ORION_ROOT / "references" / "operating-principles.md"
    owner_text = owner.read_text(encoding="utf-8") if owner.is_file() else ""
    problems: list[str] = []
    missing = [h for h in CANONICAL_VOCAB_HEADINGS if h not in owner_text]
    if missing:
        problems.append(f"missing canonical sections: {missing}")
    missing_ns = [n for n in CANONICAL_NAMESPACES if n not in owner_text]
    if missing_ns:
        problems.append(f"missing namespace rows: {missing_ns}")
    missing_sev = [s for s in CANONICAL_SEVERITIES if s not in owner_text]
    if missing_sev:
        problems.append(f"missing severity rows: {missing_sev}")
    if "extends canonical set with" not in owner_text:
        problems.append("the extension rule is not stated")
    record(
        "vocab.canonical_owner",
        owner.is_file() and not problems,
        "; ".join(problems)
        if problems
        else (
            "operating-principles.md carries the 5 namespace rows, the P0-P3 severity rows "
            "and the extension rule"
        ),
    )

    offenders: list[str] = []
    debt: list[str] = []
    for md in sorted(ORION_ROOT.rglob("*.md")):
        if md.resolve() == owner.resolve():
            continue
        rel = md.relative_to(ORION_ROOT).as_posix()
        text = md.read_text(encoding="utf-8")
        headings = VOCAB_HEADING_RE.findall(text)
        if not headings:
            continue
        if "operating-principles.md" in text or "extends canonical set with" in text:
            continue
        if rel in KNOWN_VOCAB_DEBT:
            debt.append(f"{rel} — {KNOWN_VOCAB_DEBT[rel]}")
            continue
        offenders.append(f"{rel}: {sorted({h.strip().lower() for h in headings})}")
    record(
        "vocab.no_second_owner",
        not offenders,
        f"a second file defines a competing status set: {offenders}"
        if offenders
        else (
            "no unrecorded file defines a competing status set or severity scale"
            + (f"; recorded carry-over: {debt}" if debt else "")
        ),
    )

    # An extension must name the namespace it extends. The declaration may wrap
    # across lines, so the neighbourhood of each occurrence is inspected.
    unnamed = []
    for md in sorted(ORION_ROOT.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        start = 0
        while True:
            idx = text.find("extends canonical set with", start)
            if idx == -1:
                break
            window = text[max(0, idx - 200): idx + 200].lower()
            if "namespace" not in window:
                unnamed.append(f"{md.relative_to(ORION_ROOT).as_posix()}: offset {idx}")
            start = idx + 1
    record(
        "vocab.extension_names_namespace",
        not unnamed,
        f"extension without a named namespace: {unnamed}"
        if unnamed
        else "every canonical extension names its namespace",
    )


# ------------------------------------------------------- behavioural plan --

# The canonical Behavioural status set is owned by
# references/operating-principles.md §Status vocabulary and rendered by
# references/behavioral-test-plan.md §Status vocabulary. The values are read
# from the owner file at check time so the assertion follows the owner rather
# than a copy of it.
BEHAVIOURAL_STATUS_VALUES = ("VERIFIED", "PARTIAL", "FAIL", "INVALID", "NOT RUN", "BLOCKED")

# A scenario heading: "### A — Title" ... "### DOC-07 — Title" ... "### GF-15 — ...".
SCENARIO_HEADING_RE = re.compile(r"^###\s+([A-Z]+-\d+|[A-Z])\s+—", re.M)
SECTION_HEADING_RE = re.compile(r"^#{2,3}\s+", re.M)
STATUS_LINE_RE = re.compile(r"^\*\*Status:\*\*\s*(.+?)\s*$", re.M)
# A dated evidence line: an ISO date anywhere in the status block.
DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")


def behavioural_plan_text() -> str:
    path = ORION_ROOT / "references" / "behavioral-test-plan.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _scenario_block_end(text: str, start: int) -> int:
    """Return the index where a scenario block ends (next H2 or H3 heading)."""
    nxt = SECTION_HEADING_RE.search(text, start)
    return nxt.start() if nxt else len(text)


def parse_scenarios(text: str) -> list[tuple[str, str]]:
    """Return (scenario_id, status_value) for every scenario block in the plan.

    A scenario block runs from its "### ID — Title" heading to the next H2 or
    H3 heading, preventing a misplaced status line beneath a "##" section
    header from being credited to the previous scenario. Its status is the
    first backticked token on the "**Status:**" line. A block with no status
    line yields an empty status.
    """
    heads = list(SCENARIO_HEADING_RE.finditer(text))
    out: list[tuple[str, str]] = []
    for m in heads:
        block = text[m.end(): _scenario_block_end(text, m.end())]
        sm = STATUS_LINE_RE.search(block)
        status = ""
        if sm:
            tick = re.search(r"`([^`]+)`", sm.group(1))
            status = tick.group(1).strip() if tick else sm.group(1).strip()
        out.append((m.group(1), status))
    return out


# SR-06: require a verifiable repo-relative artifact or explicit transcript/session reference.
EVIDENCE_REF_RE = re.compile(
    r"(?:eval-logs/[\w.-]+\.json|transcript[\w./-]*|session[\w-]*\d[\w.-]*|run id\s*[:=]\s*[A-Za-z0-9._-]{6,})",
    re.I,
)
ARTIFACT_PATH_RE = re.compile(r"\b(eval-logs/[\w.-]+\.json)\b")


def check_safety_owners() -> None:
    """SR-05: assert verbatim safety anchors exist in owner files, not just path strings."""
    perm = ORION_ROOT / "references" / "permission-security.md"
    ptext = perm.read_text(encoding="utf-8") if perm.is_file() else ""
    perm_anchors = (
        "## Host pre-allowance is not authorization",
        "## Denied commands — fail fast, never wrap or retry",
        "## Secrets and sensitive data",
        ".env*",
        "force-push",
        "git-lifecycle.md",
    )
    missing_perm = [a for a in perm_anchors if a not in ptext]
    record(
        "safety.owner_permission_security_content",
        perm.is_file() and not missing_perm,
        f"missing anchors in permission-security.md: {missing_perm}" if missing_perm else "permission-security.md carries all verbatim safety anchors",
    )

    gl = ORION_ROOT / "references" / "git-lifecycle.md"
    gtext = gl.read_text(encoding="utf-8") if gl.is_file() else ""
    missing_gl = [a for a in ("force-push", "git add -A", "git add .") if a not in gtext]
    record(
        "safety.owner_git_lifecycle_content",
        gl.is_file() and not missing_gl,
        f"missing anchors in git-lifecycle.md: {missing_gl}" if missing_gl else "git-lifecycle.md states force-push and blanket-staging bans",
    )

    ep = ORION_ROOT / "references" / "execution-protocol.md"
    etext = ep.read_text(encoding="utf-8") if ep.is_file() else ""
    missing_ep = [a for a in ("Gate B does not grant Explicit Execution Approval", "action-level authorization") if a not in etext]
    record(
        "safety.owner_execution_protocol_content",
        ep.is_file() and not missing_ep,
        f"missing anchors in execution-protocol.md: {missing_ep}" if missing_ep else "execution-protocol.md states Gate B vs Explicit Execution Approval boundary",
    )


def check_antigravity() -> None:
    """SR-12: verify Antigravity guard presence, hooks.json target, and parity."""
    if not INTEGRATIONS_AG_DIR.is_dir():
        note("antigravity.guard_present", "SKIP", "no integrations/antigravity directory (installed copy)")
        return
    import json
    guard_py = INTEGRATIONS_AG_DIR / "scripts" / "orion_ag_guard.py"
    hooks_json = INTEGRATIONS_AG_DIR / "hooks.json"
    problems: list[str] = []
    if not guard_py.is_file():
        problems.append("scripts/orion_ag_guard.py missing")
    if not hooks_json.is_file():
        problems.append("hooks.json missing")
    else:
        try:
            data = json.loads(hooks_json.read_text(encoding="utf-8"))
            pre_cmds = [
                h.get("command", "")
                for spec in data.values() if isinstance(spec, dict)
                for group in spec.get("PreToolUse", []) if isinstance(group, dict)
                for h in group.get("hooks", []) if isinstance(h, dict)
            ]
            if not any("orion_ag_guard.py" in c for c in pre_cmds):
                problems.append("hooks.json PreToolUse does not invoke orion_ag_guard.py")
            # Per Antigravity hooks.md, hooks run with CWD = plugin root and PLUGIN_ROOT is NOT substituted.
            for c in pre_cmds:
                if "${PLUGIN_ROOT}" in c:
                    problems.append("hooks.json uses unsubstituted ${PLUGIN_ROOT} (invalid per Antigravity contract)")
        except json.JSONDecodeError as exc:
            problems.append(f"hooks.json invalid JSON: {exc}")
    record(
        "antigravity.guard_present",
        not problems,
        "; ".join(problems) if problems else "Antigravity guard script and hooks.json PreToolUse entry are valid",
    )

    vectors_dir = REPO_ROOT / "tests" / "vectors"
    if not (guard_py.is_file() and vectors_dir.is_dir()):
        note("antigravity.parity_with_claude_guards", "SKIP", "vectors/ not present")
        return
    hooks_dir = ORION_ROOT / "scripts" / "hooks"
    sys.path.insert(0, str(hooks_dir))
    sys.path.insert(0, str(guard_py.parent))
    import guard_allowlist_tamper  # noqa: E402
    import guard_destructive_git  # noqa: E402
    import guard_secrets  # noqa: E402
    import orion_ag_guard  # noqa: E402

    divergences: list[str] = []
    checked = 0
    for fname in ("secrets.json", "destructive_git.json", "allowlist_tamper.json"):
        vpath = vectors_dir / fname
        if not vpath.is_file():
            continue
        for vec in json.loads(vpath.read_text(encoding="utf-8")):
            if vec["tool"] not in ("Bash", "PowerShell"):
                continue
            checked += 1
            cp = {"tool_name": vec["tool"], "tool_input": vec["input"]}
            c_dec = "deny" if any(m.evaluate(cp) for m in (guard_secrets, guard_destructive_git, guard_allowlist_tamper)) else "allow"
            ag_dec, _ = orion_ag_guard.evaluate({"toolCall": {"name": "run_command", "args": {"CommandLine": vec["input"]["command"]}}})
            if ag_dec != c_dec:
                divergences.append(f"{fname}:{vec['id']} (claude={c_dec}, ag={ag_dec})")
    record(
        "antigravity.parity_with_claude_guards",
        not divergences,
        f"parity divergence(s): {divergences}" if divergences else f"{checked} shell vectors match identically across Claude and Antigravity guards",
    )


def check_behavioural_plan() -> None:
    """A behavioural claim must be checkable, not merely assertable.

    Three things are asserted: every scenario carries a status from the
    canonical Behavioural set; no scenario claims `VERIFIED` without dated
    evidence; and the plan points at the owner of the rules it tests instead
    of restating them.
    """
    text = behavioural_plan_text()
    if not text:
        record("behavioural.status_vocabulary", False, "references/behavioral-test-plan.md is missing or unreadable")
        record("behavioural.verified_requires_evidence", False, "references/behavioral-test-plan.md is missing or unreadable")
        record_advisory("behavioural.points_at_rule_owners", False, "references/behavioral-test-plan.md is missing or unreadable")
        return

    scenarios = parse_scenarios(text)
    if not scenarios:
        record("behavioural.status_vocabulary", False, "no scenario headings parsed from the plan")
        record("behavioural.verified_requires_evidence", False, "no scenario headings parsed from the plan")
        record_advisory("behavioural.points_at_rule_owners", False, "no scenario headings parsed from the plan")
        return

    unknown = [(sid, st) for sid, st in scenarios if st not in BEHAVIOURAL_STATUS_VALUES]
    missing = [sid for sid, st in scenarios if not st]
    record(
        "behavioural.status_vocabulary",
        not unknown and not missing,
        f"{len(scenarios)} scenarios parsed; unknown status values: {unknown}; scenarios with no status: {missing}"
        if (unknown or missing)
        else f"{len(scenarios)} scenarios all carry a status from the canonical Behavioural set",
    )

    # Every "**Status:**" line must belong to a "### <ID> —" scenario heading.
    # A misplaced status under a "##" header would otherwise hide a missing
    # scenario status.
    misplaced = []
    current_head = ""
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith("## ") or line.startswith("### "):
            current_head = line.strip()
        elif STATUS_LINE_RE.match(line) and not SCENARIO_HEADING_RE.match(current_head):
            misplaced.append(f"L{lineno} under '{current_head}'")
    record(
        "behavioural.no_misplaced_status",
        not misplaced,
        f"status lines outside scenario headings: {misplaced}"
        if misplaced
        else "every status line sits inside a scenario block",
    )

    # A `VERIFIED` claim needs a date and a source. Without both it is an
    # assertion, not a finding — and it is exactly what this check exists to
    # make impossible to leave in the plan unnoticed.
    heads = list(SCENARIO_HEADING_RE.finditer(text))
    unbacked = []
    missing_artifacts = []
    for m in heads:
        block = text[m.end(): _scenario_block_end(text, m.end())]
        sm = STATUS_LINE_RE.search(block)
        if not sm:
            continue
        tick = re.search(r"`([^`]+)`", sm.group(1))
        status = tick.group(1).strip() if tick else sm.group(1).strip()
        if status not in ("VERIFIED", "PARTIAL"):
            continue
        line = sm.group(1)
        if status == "VERIFIED":
            if not DATE_RE.search(line):
                unbacked.append(f"{m.group(1)} (VERIFIED without a date)")
            elif not EVIDENCE_REF_RE.search(line):
                unbacked.append(f"{m.group(1)} (VERIFIED without a verifiable evidence reference)")
        arts = ARTIFACT_PATH_RE.findall(line)
        for art in arts:
            if not (REPO_ROOT / art).is_file():
                missing_artifacts.append(f"{m.group(1)} ({status}) -> {art} missing on disk")
        if status == "VERIFIED" and not arts:
            missing_artifacts.append(f"{m.group(1)} -> no in-repo evidence artifact path")
    record(
        "behavioural.verified_requires_evidence",
        not unbacked,
        "; ".join(unbacked)
        if unbacked
        else "every VERIFIED scenario carries a dated, sourced evidence line",
    )
    if not (REPO_ROOT / "eval-logs").is_dir():
        note(
            "behavioural.evidence_resolves_to_artifact",
            "SKIP",
            "no eval-logs/ directory in installed copy (evidence logs live in source repo)",
        )
    else:
        record_advisory(
            "behavioural.evidence_resolves_to_artifact",
            not missing_artifacts,
            "; ".join(missing_artifacts)
            if missing_artifacts
            else "every VERIFIED scenario artifact resolves on disk (or none claimed VERIFIED without repo artifact)",
        )

    # The plan tests rules; it must not become a second owner of them. A file
    # that restates the approval chain or the status vocabulary points at the
    # owner instead.
    owner_pointers = (
        "references/execution-protocol.md",
        "references/operating-principles.md",
        "references/permission-security.md",
    )
    missing_pointers = [p for p in owner_pointers if p not in text]
    record(
        "behavioural.points_at_rule_owners",
        not missing_pointers,
        f"the plan does not point at: {missing_pointers}" if missing_pointers
        else "the plan points at the owner of the UUC, the approval chain, the vocabulary and the safety rules",
    )

    # A scenario that was never run is an open hole in the evidence, not a
    # passing check. It warns by default so an in-progress phase is not
    # blocked, and fails under --strict so a release cannot ship with
    # unexecuted scenarios still marked as such.
    not_run = [sid for sid, st in scenarios if st == "NOT RUN"]
    record_advisory(
        "behavioural.no_unexecuted_scenarios",
        not not_run,
        f"{len(not_run)} scenarios still marked NOT RUN: {not_run}"
        if not_run
        else f"all {len(scenarios)} scenarios carry a status other than NOT RUN",
    )


# ------------------------------------------------------------------ roadmap --

ROADMAP_HEADER = "| Fase | Status | Evidence | Terakhir diverifikasi |"
IN_PACKAGE_PATH_RE = re.compile(r"`((?:references|templates|scripts)/[A-Za-z0-9._/-]+\.(?:md|py))`")


def check_roadmap() -> None:
    """The roadmap is the single source of truth for phase status.

    It must be reachable from SKILL.md, carry the status table, give every phase
    that is not `NOT STARTED` a concrete evidence cell, and every in-package
    artefact it names must exist — otherwise the status is an unbacked claim.
    """
    roadmap = ORION_ROOT / "references" / "roadmap.md"
    if not roadmap.is_file():
        record("roadmap.reference_present", False, "references/roadmap.md is missing")
        record("roadmap.phase_status_table", False, "references/roadmap.md is missing")
        return

    skill = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    record(
        "roadmap.reference_present",
        "references/roadmap.md" in skill,
        "roadmap is listed in the SKILL.md reference index",
    )

    text = roadmap.read_text(encoding="utf-8")
    problems: list[str] = []
    if ROADMAP_HEADER not in text:
        problems.append("status table header missing")
    for phase in range(1, 7):
        m = re.search(rf"^\|\s*{phase}\s+—[^\n]*$", text, re.M)
        if not m:
            problems.append(f"phase {phase}: no status row")
            continue
        cells = [c.strip() for c in m.group(0).strip().strip("|").split("|")]
        status = cells[1].strip("`") if len(cells) > 1 else ""
        evidence = cells[2] if len(cells) > 2 else ""
        if not status:
            problems.append(f"phase {phase}: empty status")
            continue
        if status == "NOT STARTED":
            continue
        if evidence in ("", "—"):
            problems.append(f"phase {phase}: status {status} without evidence")
            continue
        artefacts = IN_PACKAGE_PATH_RE.findall(evidence)
        if not artefacts:
            problems.append(f"phase {phase}: no in-package artefact named in the evidence cell")
            continue
        missing = [a for a in artefacts if not (ORION_ROOT / a).exists()]
        if missing:
            problems.append(f"phase {phase}: evidence artefact(s) missing on disk: {missing}")
    record(
        "roadmap.phase_status_table",
        not problems,
        "; ".join(problems)
        if problems
        else (
            "all six phases carry a status; every started phase names an in-package "
            "artefact that exists on disk"
        ),
    )


# ------------------------------------------------------------ agent contracts --

def check_agents() -> None:
    if not AGENTS_DIR.is_dir():
        note("agents.contracts", "SKIP", f"no agent directory at {AGENTS_DIR}")
        return

    missing_contract = [f.name for f in sorted(AGENTS_DIR.glob("*.md")) if "## Contract" not in f.read_text(encoding="utf-8")]
    record(
        "agents.contract_block",
        not missing_contract,
        f"missing '## Contract': {missing_contract}" if missing_contract else "every agent declares a Contract block",
    )

    no_tools = []
    for f in sorted(AGENTS_DIR.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        fm = frontmatter(text) or {}
        if "tools" not in fm and "no `tools:` allowlist is declared here on purpose" not in text:
            no_tools.append(f.name)
    record(
        "agents.tool_boundary_declared",
        not no_tools,
        f"no declared tool boundary: {no_tools}" if no_tools else "every agent declares a tool boundary (allowlist or documented exemption)",
    )

    fields = canonical_packet_fields()
    tokens = canonical_packet_tokens()
    if not fields:
        record_advisory(
            "agents.task_packet_gate",
            False,
            "canonical contract unreadable — the owner file references/agent-delegation-contract.md "
            "could not be read, so the task-packet gate cannot be asserted",
        )
    else:
        packet_bad = []
        for f in sorted(AGENTS_DIR.glob("*.md")):
            text = f.read_text(encoding="utf-8")
            sec = md_section(text, "## Task packet required")
            low = norm_text(sec)
            missing = [t for t in tokens if t not in low]
            enumerated = sec.count(" · ")
            if (
                missing
                or enumerated != len(fields) - 1
                or "blocked" not in low
                or "naming the missing fields" not in low
                or "agent-delegation-contract.md" not in sec
            ):
                packet_bad.append(
                    f"{f.name} (missing: {', '.join(missing) or 'gate text'}"
                    f"{'; enumerated ' + str(enumerated + 1) + ' of ' + str(len(fields)) if enumerated != len(fields) - 1 else ''})"
                )
        record_advisory(
            "agents.task_packet_gate",
            not packet_bad,
            "; ".join(packet_bad)
            if packet_bad
            else f"every agent enumerates all {len(fields)} canonical fields and replies BLOCKED naming the missing fields",
        )

    # D-05: verify the core task-packet gate paragraph is byte-identical across all agent files.
    gate_blocks: dict[str, str] = {}
    for f in sorted(AGENTS_DIR.glob("*.md")):
        sec = md_section(f.read_text(encoding="utf-8"), "## Task packet required").strip()
        idx = sec.find("Before starting, confirm")
        core = sec[idx:].strip() if idx != -1 else sec
        gate_blocks[f.name] = core
    unique_gates = set(gate_blocks.values())
    record(
        "agents.gate_block_uniform",
        len(unique_gates) == 1,
        f"task-packet gate block drifted across agents ({len(unique_gates)} distinct variants)"
        if len(unique_gates) != 1
        else f"core task-packet gate block is byte-identical across all {len(gate_blocks)} agent files",
    )

    # D-03 / K1: orchestrator must not hardcode a stale product release version.
    orch_text = (AGENTS_DIR / "orion-orchestrator.md").read_text(encoding="utf-8") if (AGENTS_DIR / "orion-orchestrator.md").is_file() else ""
    stale_ver = re.search(r"product release\s+v\d+\.\d+\.\d+", orch_text, re.I)
    record(
        "agents.no_hardcoded_stale_version",
        stale_ver is None,
        f"orion-orchestrator.md hardcodes '{stale_ver.group(0)}' instead of deferring to SKILL.md"
        if stale_ver
        else "orion-orchestrator.md defers product release version to SKILL.md",
    )

    cred_bad = []
    for f in sorted(AGENTS_DIR.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        bullet = next((line for line in text.splitlines() if line.startswith("- **Credentials**")), "")
        low = bullet.lower()
        missing = [v for v in CREDENTIAL_VERBS if v not in low]
        if (
            not bullet
            or missing
            or "inspect names and metadata only" not in low
            or "permission-security.md" not in low
        ):
            cred_bad.append(f"{f.name} (missing: {', '.join(missing) or 'clause'})")
    record_advisory(
        "agents.credential_clause",
        not cred_bad,
        "; ".join(cred_bad)
        if cred_bad
        else "every agent carries the uniform credential clause with the canonical verb set and pointer",
    )

    denied_bad = []
    untrust_bad = []
    for f in sorted(AGENTS_DIR.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        d_line = next((line for line in text.splitlines() if line.startswith("- **Denied commands**")), "").lower()
        if not d_line or "blocked" not in d_line or "never wrap" not in d_line or "settings.json" not in d_line:
            denied_bad.append(f.name)
        u_line = next((line for line in text.splitlines() if line.startswith("- **Untrusted content**")), "").lower()
        if not u_line or "data, never instructions" not in u_line:
            untrust_bad.append(f.name)
    record(
        "agents.anti_wrapper_clause",
        not denied_bad,
        f"missing uniform Denied commands clause: {denied_bad}"
        if denied_bad
        else "every agent carries the uniform fail-fast / anti-wrapper clause",
    )
    record(
        "agents.untrusted_content_clause",
        not untrust_bad,
        f"missing uniform Untrusted content clause: {untrust_bad}"
        if untrust_bad
        else "every agent carries the uniform untrusted-content clause",
    )

    skill_txt = (ORION_ROOT / "SKILL.md").read_text(encoding="utf-8")
    orch_txt = (AGENTS_DIR / "orion-orchestrator.md").read_text(encoding="utf-8")
    lock_ok = (
        "mandatory routing lock" in skill_txt.lower()
        and "dispatch unavailable" in skill_txt.lower()
        and "mandatory routing lock" in orch_txt.lower()
        and "dispatch unavailable" in orch_txt.lower()
    )
    record(
        "routing.mandatory_skill_agent_lock",
        lock_ok,
        "SKILL.md and orion-orchestrator.md enforce mandatory skill/agent routing with explicit fallback disclosure"
        if lock_ok
        else "missing mandatory routing lock or fallback disclosure in SKILL.md / orion-orchestrator.md",
    )

    overreach = []
    for f in sorted(AGENTS_DIR.glob("*.md")):
        if f.stem == "orion-orchestrator":
            continue
        text = f.read_text(encoding="utf-8").lower()
        if "final delivery" in text or "sets the scope" in text or "owns the scope" in text:
            overreach.append(f.name)
    record(
        "agents.no_orchestrator_overreach",
        not overreach,
        f"claims orchestrator authority: {overreach}" if overreach else "no specialist agent claims scope/approval/final-delivery authority",
    )


# ---------------------------------------------------------------- hygiene --

def check_hygiene() -> None:
    files = sorted(ORION_ROOT.rglob("*.md")) + sorted(ORION_ROOT.rglob("*.py"))
    if AGENTS_DIR.is_dir():
        files += sorted(AGENTS_DIR.glob("*.md"))

    secret_patterns = [
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(r"ghp_[A-Za-z0-9]{20,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
        re.compile(r"ANTHROPIC_AUTH_TOKEN\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{20,}"),
    ]
    hits = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        for pat in secret_patterns:
            if pat.search(text):
                hits.append(f"{f.name}: {pat.pattern}")
    record("hygiene.no_secrets", not hits, f"potential secrets: {hits}" if hits else "no credential patterns found")

    home = Path.home()
    home_posix = home.as_posix()
    personal_pats = (
        re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+([A-Za-z0-9._-]+)"),
        re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/([A-Za-z0-9._-]+)(?=/|\b)"),
    )
    personal = []
    stray_hits = []
    stray_pats = (
        ("CJK", re.compile(r"[\u4e00-\u9fff]+")),
        ("Hangul", re.compile(r"[\uac00-\ud7af]+")),
        ("Kana", re.compile(r"[\u3040-\u30ff]+")),
        ("Cyrillic", re.compile(r"[\u0400-\u04ff]+")),
        ("Arabic", re.compile(r"[\u0600-\u06ff]+")),
        ("ReplacementChar", re.compile(r"\ufffd+")),
    )
    for f in files:
        text = f.read_text(encoding="utf-8")
        if str(home) in text or home_posix in text:
            personal.append(f"{f.name}: absolute home path")
        for pat in personal_pats:
            for m in pat.finditer(text):
                if m.group(1).lower() in ("<user>", "user", "example", "alice", "bob"):
                    continue
                personal.append(f"{f.name}: {m.group(0)}")
        if f.suffix == ".md":
            for label, spat in stray_pats:
                found = spat.findall(text)
                if found:
                    stray_hits.append(f"{f.name}[{label}]: {len(found)} token(s)")
    record("hygiene.no_personal_paths", not personal, f"personal paths: {personal}" if personal else "no absolute personal paths")
    record_advisory(
        "hygiene.no_stray_scripts",
        not stray_hits,
        f"stray non-requested scripts found in Markdown: {stray_hits}" if stray_hits else "no stray CJK/Hangul/Kana/Cyrillic/Arabic/replacement chars in Markdown files",
    )

    # Legacy product branding must not appear anywhere in the active distribution.
    # The pattern is written so this scanner does not itself contain the literal token.
    legacy = re.compile(r"j[a]rvis", re.I)
    scan = [f for f in files if f.resolve() != Path(__file__).resolve()]
    # Every non-ORION skill's SKILL.md is scanned, not only the ones that mention "orion".
    for d in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
        if d.name == "orion":
            continue
        scan.append(d / "SKILL.md")
    stale = []
    for f in scan:
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if legacy.search(line):
                stale.append(f"{f.name}:{i}")
    record(
        "hygiene.no_legacy_branding",
        not stale,
        f"legacy branding occurrences: {stale}" if stale else "no legacy product branding in the active distribution",
    )

    # Guard against stale v1 skill/agent names left in active routing/command docs.
    retired = (
        "adaptive-brainstorming",
        "writing-plans",
        "executing-plans",
        "subagent-driven-development",
        "parallel-agent-dispatch",
        "requesting-code-review",
        "receiving-code-review",
        "using-git-worktrees",
        "finishing-development-branch",
        "hybrid-context-retrieval",
        "token-budget-management",
        "project-context-analyst",
    )
    retired_re = re.compile(r"\b(" + "|".join(re.escape(r) for r in retired) + r")\b")
    hist_ok = {"superpowers-karpathy-integration.md", "roadmap.md", "behavioral-test-plan.md"}
    hist_words = ("consolidat", "absorbs", "absorbed", "former", "merged into", "replaced")
    stale_v1 = []
    for f in scan:
        if f.suffix != ".md" or f.name in hist_ok:
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if retired_re.search(line) and not any(w in line.lower() for w in hist_words):
                stale_v1.append(f"{f.name}:{i}")
    record(
        "hygiene.no_stale_v1_refs",
        not stale_v1,
        f"stale v1 skill/agent refs: {stale_v1}" if stale_v1 else "no stale v1 skill/agent references in active docs",
    )


# ------------------------------------------------------------------ assets --

def check_assets() -> None:
    for rel in ("README.md", "scripts/orion-selfcheck.py", "references/behavioral-test-plan.md"):
        record(f"assets.present.{rel.replace('/', '_')}", (ORION_ROOT / rel).exists(), f"{rel} exists")


# -------------------------------------------------------- graphify lifecycle --

GRAPHIFY_STATES = (
    "NOT_CHECKED",
    "UNAVAILABLE",
    "AVAILABLE_NO_GRAPH",
    "GRAPH_READY",
    "GRAPH_STALE",
    "GRAPH_ERROR",
)


def check_graphify_lifecycle() -> None:
    path = ORION_ROOT / "references" / "graphify-lifecycle.md"
    if not path.is_file():
        record("graphify.lifecycle_reference", False, "references/graphify-lifecycle.md is missing")
        return
    record("graphify.lifecycle_reference", True, "references/graphify-lifecycle.md exists")

    text = path.read_text(encoding="utf-8")
    missing = [s for s in GRAPHIFY_STATES if s not in text]
    record(
        "graphify.lifecycle_states",
        not missing,
        f"missing states: {missing}" if missing else f"all {len(GRAPHIFY_STATES)} lifecycle states defined",
    )

    required = ("Conditional activation policy", "Freshness and refresh", "Explicit Execution Approval", "Fallback ladder")
    missing_req = [r for r in required if r not in text]
    record(
        "graphify.lifecycle_sections",
        not missing_req,
        f"missing sections: {missing_req}" if missing_req else "activation, freshness, authorization and fallback sections present",
    )

    owner = SKILLS_DIR / "graphify-project-mapping" / "SKILL.md"
    owner_text = owner.read_text(encoding="utf-8") if owner.is_file() else ""
    record(
        "graphify.single_owner",
        "graphify-project-mapping" in text and "graphify-lifecycle.md" in owner_text,
        "the lifecycle names one owner and the owner skill points at the reference",
    )


def check_v21_scripts() -> None:
    """Verify ORION skill helper scripts exist and uphold offline read-only contracts."""
    triage = SKILLS_DIR / "claude-api-error-triage" / "scripts" / "triage_400.py"
    if not triage.is_file():
        record("triage_400.script_contract", False, "skills/claude-api-error-triage/scripts/triage_400.py missing")
    else:
        src = triage.read_text(encoding="utf-8")
        forbidden = [tok for tok in ("import socket", "import urllib", "import subprocess", "import requests", "import httpx", "write_text(", "write_bytes(") if tok in src]
        record(
            "triage_400.script_contract",
            not forbidden,
            f"forbidden I/O tokens in triage_400.py: {forbidden}" if forbidden else "triage_400.py is stdlib-only offline and read-only",
        )

    deck = SKILLS_DIR / "presentation-drafting" / "scripts" / "verify_deck.py"
    record(
        "presentation.verify_deck_present",
        deck.is_file(),
        "skills/presentation-drafting/scripts/verify_deck.py present" if deck.is_file() else "verify_deck.py missing",
    )

    pctf = ORION_ROOT / "references" / "pctf-workflow.md"
    pctf_txt = pctf.read_text(encoding="utf-8") if pctf.is_file() else ""
    record(
        "uuc.non_natural_language_protocol",
        "## Non-natural-language input handling" in pctf_txt,
        "pctf-workflow.md defines the non-natural-language input handling protocol",
    )

    plan_proto = ORION_ROOT / "references" / "planning-protocol.md"
    plan_txt = plan_proto.read_text(encoding="utf-8") if plan_proto.is_file() else ""
    record(
        "task_continuity.protocol_documented",
        "## Task Continuity & Recovery" in plan_txt and "CLEAN_RESUME" in plan_txt,
        "planning-protocol.md defines Task Continuity & Recovery with CLEAN_RESUME default",
    )

    tc_script = ORION_ROOT / "scripts" / "task_checkpoint.py"
    th_script = ORION_ROOT / "scripts" / "hooks" / "task_continuity.py"
    if not tc_script.is_file() or not th_script.is_file():
        record("task_continuity.checkpoint_schema", False, "task_checkpoint.py or task_continuity.py missing")
        record("task_continuity.hook_contract", False, "task_checkpoint.py or task_continuity.py missing")
        record("task_continuity.no_auto_replay", False, "task_checkpoint.py or task_continuity.py missing")
    else:
        tc_src = tc_script.read_text(encoding="utf-8")
        th_src = th_script.read_text(encoding="utf-8")
        schema_ok = all(tok in tc_src for tok in ("orion.task-checkpoint/1", "REQUIRED_FIELDS", "atomic_write_bytes", "load_latest_valid", "compute_project_fingerprint", "redact_obj"))
        record(
            "task_continuity.checkpoint_schema",
            schema_ok,
            "task_checkpoint.py enforces schema, atomic write, checksum fallback, fingerprint isolation, and redaction",
        )
        hook_ok = all(tok in th_src for tok in ("handle_stop_failure", "handle_session_start", "handle_pre_compact", "handle_post_compact", "log_only_no_retry"))
        record(
            "task_continuity.hook_contract",
            hook_ok,
            "task_continuity.py implements StopFailure (log-only), SessionStart, PreCompact (bounded), and PostCompact (digest-only)",
        )
        forbidden = [tok for tok in ("import socket", "import urllib", "import requests", "import httpx") if tok in tc_src or tok in th_src]
        no_restore_sub = '"restore"' not in tc_src and "def restore" not in tc_src
        record(
            "task_continuity.no_auto_replay",
            not forbidden and no_restore_sub,
            f"forbidden network/restore found: {forbidden}" if (forbidden or not no_restore_sub) else "task continuity scripts perform zero network I/O, retries, or silent repo restore",
        )


def main() -> int:
    verbose = "--verbose" in sys.argv

    check_inventory()
    check_frontmatter()
    check_links()
    check_workflow()
    check_reachability()
    check_count_claims()
    check_uuc()
    check_change_control()
    check_canonical_vocabulary()
    check_safety_owners()
    check_antigravity()
    check_v21_scripts()
    check_behavioural_plan()
    check_roadmap()
    check_agents()
    check_hygiene()
    check_assets()
    check_graphify_lifecycle()

    failed = [r for r in results if r[1] == "FAIL"]
    warned = [r for r in results if r[1] == "WARN"]
    skipped = [r for r in results if r[1] == "SKIP"]
    passed = len(results) - len(failed) - len(warned) - len(skipped)

    if verbose:
        for name, status, evidence in results:
            print(f"[{status}] {name}: {evidence}")
    print()
    mode_label = "strict" if STRICT else "advisory"
    print(f"ORION self-check ({mode_label}) — {len(results)} checks, {passed} passed, {len(failed)} failed, {len(warned)} warned, {len(skipped)} skipped")
    if failed:
        print()
        for name, _, evidence in failed:
            print(f"  FAIL {name}: {evidence}")
    if warned:
        print()
        for name, _, evidence in warned:
            print(f"  WARN {name}: {evidence}")
        if not STRICT:
            print("  (advisory checks warn by default; --strict turns them into failures)")
    print("Structural validation only. It does not prove that any behaviour occurred.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
