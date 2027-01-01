#!/usr/bin/env python3
"""ORION Task Continuity & Recovery — Work Checkpoint CLI helper.

Pure standard library. Offline. Zero network I/O, zero automatic Git mutations,
zero automatic retries or replay of UNKNOWN external operations.

Stores durable checkpoints outside the repository by default:
    <ORION_STATE_HOME>/tasks/<project_fingerprint>/<task_id>/
        CHECKPOINT.md
        checkpoint.json
        journal.jsonl
        integrity.sha256
        incidents/<incident_id>.json
        generations/000001.json ...

Subcommands:
    init             Create a new task checkpoint
    capture          Record a new durable generation (atomic write + checksum)
    validate         Read-only schema, project-fingerprint, and integrity check
    list             List tasks for the current (or given) project
    show             Print CHECKPOINT.md (or JSON with --json) for a task
    export-redacted  Write a sanitized portable JSON copy to an explicit path
                     (strips local absolute paths and redacts secret patterns)

Note: intentionally provides NO silent `restore` command that overwrites repo files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "orion.task-checkpoint/1"
DEFAULT_MAX_GENERATIONS = 20
MAX_CHECKPOINT_BYTES = 131_072
ALLOWED_TASK_STATUSES = {"ACTIVE", "RECOVERY_REQUIRED", "COMPLETED", "ARCHIVED", "BLOCKED"}
ALLOWED_OP_STATUSES = {"NOT_STARTED", "IN_PROGRESS", "SUCCEEDED", "FAILED", "UNKNOWN"}
REQUIRED_FIELDS = (
    "schema",
    "task_id",
    "generation",
    "status",
    "updated_at",
    "project",
    "objective",
    "scope",
    "decisions",
    "milestones",
    "working_tree",
    "tests",
    "operations",
    "session",
    "risks",
    "next_action",
    "unverified",
)

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{12,}"),
    re.compile(r"(?i)((?:api[_-]?key|token|password|secret)[\"']?\s*[:=]\s*[\"']?)[^\s\"',;}]{8,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
)
PERSONAL_PATH_PATS = (
    re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+([A-Za-z0-9._-]+)"),
    re.compile(r"(?<![A-Za-z0-9_])/(?:Users|home)/([A-Za-z0-9._-]+)(?=/|\b)"),
)


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def resolve_state_home() -> Path:
    env = os.environ.get("ORION_STATE_HOME", "").strip()
    if env:
        return Path(env).expanduser().resolve()
    if os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "").strip()
        if local_app:
            return (Path(local_app) / "orion" / "state").resolve()
    xdg = os.environ.get("XDG_STATE_HOME", "").strip()
    if xdg:
        return (Path(xdg) / "orion").resolve()
    return (Path.home() / ".local" / "state" / "orion").resolve()


def compute_project_fingerprint(project_dir: Path) -> str:
    resolved = project_dir.resolve()
    # Use normalized absolute path so distinct workspaces never collide.
    norm = resolved.as_posix().lower() if os.name == "nt" else resolved.as_posix()
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:24]


def redact_string(value: str, strip_paths: bool = False) -> str:
    out = value
    for pat in SECRET_PATTERNS:
        if pat.groups:
            out = pat.sub(lambda m: m.group(1) + "[REDACTED]", out)
        else:
            out = pat.sub("[REDACTED]", out)
    if strip_paths:
        home = str(Path.home())
        out = out.replace(home, "<HOME>").replace(home.replace("\\", "/"), "<HOME>")
        out = PERSONAL_PATH_PATS[0].sub("<USER_DIR>", out)
        out = PERSONAL_PATH_PATS[1].sub("<USER_DIR>", out)
    return out


def redact_obj(obj: Any, strip_paths: bool = False) -> Any:
    if isinstance(obj, str):
        return redact_string(obj, strip_paths=strip_paths)
    if isinstance(obj, list):
        return [redact_obj(x, strip_paths=strip_paths) for x in obj]
    if isinstance(obj, dict):
        return {k: redact_obj(v, strip_paths=strip_paths) for k, v in obj.items()}
    return obj


def canonical_json_bytes(data: dict[str, Any]) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def probe_git_state(project_dir: Path) -> dict[str, Any]:
    """Read-only Git state snapshot. Never mutates the repository."""
    state: dict[str, Any] = {
        "branch": "unknown",
        "head": "unknown",
        "dirty": False,
        "changed_paths": [],
        "untracked_paths": [],
        "diff_digest": "",
    }
    try:
        branch = subprocess.check_output(
            ["git", "-C", str(project_dir), "branch", "--show-current"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        head = subprocess.check_output(
            ["git", "-C", str(project_dir), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
        porcelain = subprocess.check_output(
            ["git", "-C", str(project_dir), "status", "--porcelain=v1"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        changed: list[str] = []
        untracked: list[str] = []
        for line in porcelain.splitlines():
            if len(line) < 4:
                continue
            code, rel = line[:2], line[3:].strip()
            if code == "??":
                untracked.append(rel)
            else:
                changed.append(rel)
        diff_bytes = subprocess.check_output(
            ["git", "-C", str(project_dir), "diff"],
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        state["branch"] = branch or "detached"
        state["head"] = head
        state["dirty"] = bool(changed or untracked)
        state["changed_paths"] = changed[:100]
        state["untracked_paths"] = untracked[:100]
        state["diff_digest"] = hashlib.sha256(diff_bytes).hexdigest()
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        pass
    return state


def atomic_write_bytes(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError:
                pass
        os.replace(str(tmp_path), str(target))
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def validate_schema(data: Any, expected_fingerprint: str | None = None) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return False, ["checkpoint root must be a JSON object"]
    for key in REQUIRED_FIELDS:
        if key not in data:
            errors.append(f"missing required field: {key}")
    if data.get("schema") != SCHEMA_VERSION:
        errors.append(f"unexpected schema: {data.get('schema')!r} (expected {SCHEMA_VERSION!r})")
    gen = data.get("generation")
    if not isinstance(gen, int) or isinstance(gen, bool) or gen < 1:
        errors.append(f"invalid generation: {gen!r}")
    if data.get("status") not in ALLOWED_TASK_STATUSES:
        errors.append(f"invalid status: {data.get('status')!r}")
    proj = data.get("project")
    if not isinstance(proj, dict) or not isinstance(proj.get("fingerprint"), str) or not proj["fingerprint"]:
        errors.append("project.fingerprint missing or invalid")
    elif expected_fingerprint and proj["fingerprint"] != expected_fingerprint:
        errors.append(f"project fingerprint mismatch: {proj['fingerprint']} != {expected_fingerprint}")
    ops = data.get("operations")
    if isinstance(ops, list):
        for idx, op in enumerate(ops):
            if isinstance(op, dict) and op.get("status") not in ALLOWED_OP_STATUSES:
                errors.append(f"operations[{idx}].status invalid: {op.get('status')!r}")
    return (not errors), errors


def render_checkpoint_md(data: dict[str, Any]) -> str:
    proj = data.get("project", {})
    wt = data.get("working_tree", {})
    ops = data.get("operations", [])
    unknown_ops = [o for o in ops if isinstance(o, dict) and o.get("status") in ("UNKNOWN", "IN_PROGRESS")]
    lines = [
        f"# ORION Work Checkpoint — {data.get('task_id')}",
        "",
        f"- **Schema:** `{data.get('schema')}`",
        f"- **Generation:** `{data.get('generation')}`",
        f"- **Status:** `{data.get('status')}`",
        f"- **Updated:** `{data.get('updated_at')}`",
        f"- **Project fingerprint:** `{proj.get('fingerprint')}` (branch: `{proj.get('branch')}`, head: `{str(proj.get('head'))[:12]}`)",
        f"- **Dirty working tree:** `{wt.get('dirty')}` ({len(wt.get('changed_paths', []))} changed, {len(wt.get('untracked_paths', []))} untracked)",
        "",
        "## Objective",
        data.get("objective", ""),
        "",
        "## Next Action",
        data.get("next_action", ""),
        "",
    ]
    if unknown_ops:
        lines.append("## Operations Requiring Verification (DO NOT REPLAY)")
        for o in unknown_ops:
            lines.append(f"- `{o.get('operation_id')}` ({o.get('type')}) — status `{o.get('status')}`")
        lines.append("")
    if data.get("risks"):
        lines.append("## Open Risks")
        for r in data["risks"]:
            lines.append(f"- {r}")
        lines.append("")
    if data.get("unverified"):
        lines.append("## Unverified")
        for u in data["unverified"]:
            lines.append(f"- {u}")
        lines.append("")
    return "\n".join(lines)


def task_dir_for(state_home: Path, fingerprint: str, task_id: str) -> Path:
    safe_task = re.sub(r"[^A-Za-z0-9._-]", "_", task_id)
    return state_home / "tasks" / fingerprint / safe_task


def append_journal(tdir: Path, event: dict[str, Any]) -> None:
    tdir.mkdir(parents=True, exist_ok=True)
    line = json.dumps(redact_obj(event), sort_keys=True, ensure_ascii=False) + "\n"
    with (tdir / "journal.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(line)
        fh.flush()


def write_generation(
    tdir: Path,
    payload: dict[str, Any],
    event_type: str,
    max_generations: int = DEFAULT_MAX_GENERATIONS,
) -> tuple[Path, str]:
    sanitized = redact_obj(payload)
    ok, errs = validate_schema(sanitized)
    if not ok:
        raise ValueError(f"invalid checkpoint schema: {'; '.join(errs)}")
    raw = canonical_json_bytes(sanitized)
    if len(raw) > MAX_CHECKPOINT_BYTES:
        raise ValueError(f"checkpoint exceeds {MAX_CHECKPOINT_BYTES} bytes")
    digest = sha256_bytes(raw)
    gen_num = int(sanitized["generation"])
    gen_path = tdir / "generations" / f"{gen_num:06d}.json"
    atomic_write_bytes(gen_path, raw)
    atomic_write_bytes(tdir / "checkpoint.json", raw)
    atomic_write_bytes(tdir / "integrity.sha256", f"{digest}  checkpoint.json\n".encode("utf-8"))
    atomic_write_bytes(tdir / "CHECKPOINT.md", render_checkpoint_md(sanitized).encode("utf-8"))
    append_journal(
        tdir,
        {
            "ts": sanitized["updated_at"],
            "event": event_type,
            "generation": gen_num,
            "digest": digest,
            "status": sanitized["status"],
        },
    )
    # Retain only the latest N generations.
    gen_dir = tdir / "generations"
    gens = sorted(gen_dir.glob("*.json"))
    if len(gens) > max_generations:
        for old in gens[: len(gens) - max_generations]:
            try:
                old.unlink()
            except OSError:
                pass
    return tdir / "checkpoint.json", digest


def load_latest_valid(tdir: Path, expected_fingerprint: str) -> tuple[dict[str, Any] | None, str]:
    """Load canonical checkpoint if valid & digest matches; else fall back to generations/."""
    ckpt_path = tdir / "checkpoint.json"
    sig_path = tdir / "integrity.sha256"
    if ckpt_path.is_file() and sig_path.is_file():
        try:
            raw = ckpt_path.read_bytes()
            expected_sig = sig_path.read_text(encoding="utf-8").strip().split()[0]
            actual_sig = sha256_bytes(raw)
            if actual_sig == expected_sig:
                data = json.loads(raw.decode("utf-8"))
                ok, errs = validate_schema(data, expected_fingerprint=expected_fingerprint)
                if ok:
                    return data, "OK"
                reason = f"schema invalid: {'; '.join(errs)}"
            else:
                reason = "checksum mismatch"
        except (OSError, IndexError, ValueError, json.JSONDecodeError) as exc:
            reason = f"unreadable canonical checkpoint: {exc}"
    else:
        reason = "missing canonical checkpoint or integrity.sha256"

    # Attempt fallback to highest schema-valid retained generation (marked STALE).
    gen_dir = tdir / "generations"
    if gen_dir.is_dir():
        for gpath in sorted(gen_dir.glob("*.json"), reverse=True):
            try:
                gdata = json.loads(gpath.read_text(encoding="utf-8"))
                ok, _ = validate_schema(gdata, expected_fingerprint=expected_fingerprint)
                if ok:
                    return gdata, f"FALLBACK_STALE ({gpath.name}; primary reason: {reason})"
            except (OSError, ValueError, json.JSONDecodeError):
                continue
    return None, f"BLOCKED ({reason})"


def list_project_tasks(state_home: Path, fingerprint: str) -> list[dict[str, Any]]:
    proj_root = state_home / "tasks" / fingerprint
    if not proj_root.is_dir():
        return []
    out: list[dict[str, Any]] = []
    for child in sorted(proj_root.iterdir()):
        if not child.is_dir():
            continue
        data, health = load_latest_valid(child, fingerprint)
        out.append(
            {
                "task_id": child.name,
                "health": health,
                "status": data.get("status") if data else "CORRUPT",
                "generation": data.get("generation") if data else 0,
                "objective": data.get("objective", "") if data else "",
                "updated_at": data.get("updated_at", "") if data else "",
                "dir": str(child),
            }
        )
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="ORION Work Checkpoint manager (no auto-restore, no auto-retry).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize a new task checkpoint")
    p_init.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_init.add_argument("--task-id", default=None)
    p_init.add_argument("--objective", required=True)
    p_init.add_argument("--next-action", required=True)
    p_init.add_argument("--scope", action="append", default=[])
    p_init.add_argument("--session-id", default="unknown")

    p_cap = sub.add_parser("capture", help="Capture a new durable generation")
    p_cap.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_cap.add_argument("--task-id", required=True)
    p_cap.add_argument("--next-action", default=None)
    p_cap.add_argument("--status", choices=sorted(ALLOWED_TASK_STATUSES), default=None)
    p_cap.add_argument("--milestone", default=None, help="JSON or short string for a milestone")
    p_cap.add_argument("--operation", default=None, help="JSON object {operation_id,type,status,idempotency_ref}")
    p_cap.add_argument("--risk", action="append", default=[])
    p_cap.add_argument("--event", default="milestone_capture")
    p_cap.add_argument("--max-generations", type=int, default=DEFAULT_MAX_GENERATIONS)

    p_val = sub.add_parser("validate", help="Read-only integrity & project-isolation check")
    p_val.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_val.add_argument("--task-id", required=True)

    p_list = sub.add_parser("list", help="List tasks for a project")
    p_list.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_list.add_argument("--json", action="store_true")

    p_show = sub.add_parser("show", help="Show continuation brief for a task")
    p_show.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_show.add_argument("--task-id", required=True)
    p_show.add_argument("--json", action="store_true")

    p_exp = sub.add_parser("export-redacted", help="Export sanitized portable JSON checkpoint")
    p_exp.add_argument("--project-dir", type=Path, default=Path.cwd())
    p_exp.add_argument("--task-id", required=True)
    p_exp.add_argument("--out", type=Path, required=True)

    args = parser.parse_args()
    state_home = resolve_state_home()
    project_dir = args.project_dir.resolve()
    fingerprint = compute_project_fingerprint(project_dir)

    if args.cmd == "init":
        task_id = args.task_id or str(uuid.uuid4())
        tdir = task_dir_for(state_home, fingerprint, task_id)
        if (tdir / "checkpoint.json").exists():
            print(f"ERROR: task '{task_id}' already exists at {tdir}", file=sys.stderr)
            return 2
        git_state = probe_git_state(project_dir)
        payload: dict[str, Any] = {
            "schema": SCHEMA_VERSION,
            "task_id": task_id,
            "generation": 1,
            "status": "ACTIVE",
            "updated_at": now_utc_iso(),
            "project": {
                "fingerprint": fingerprint,
                "repo_root_ref": "local-only",
                "branch": git_state["branch"],
                "head": git_state["head"],
            },
            "objective": args.objective,
            "scope": args.scope,
            "decisions": [],
            "milestones": [],
            "working_tree": {
                "dirty": git_state["dirty"],
                "changed_paths": git_state["changed_paths"],
                "diff_digest": git_state["diff_digest"],
                "untracked_paths": git_state["untracked_paths"],
            },
            "tests": [],
            "operations": [],
            "session": {
                "session_id": args.session_id,
                "transcript_ref": "local-only",
                "last_known_good_marker": "",
            },
            "incident_ref": None,
            "risks": [],
            "next_action": args.next_action,
            "unverified": [],
        }
        ckpt_path, digest = write_generation(tdir, payload, "init")
        print(json.dumps({"task_id": task_id, "generation": 1, "fingerprint": fingerprint, "digest": digest, "path": str(ckpt_path)}))
        return 0

    if args.cmd == "capture":
        tdir = task_dir_for(state_home, fingerprint, args.task_id)
        current, health = load_latest_valid(tdir, fingerprint)
        if current is None:
            print(f"ERROR: cannot capture; {health}", file=sys.stderr)
            return 3
        git_state = probe_git_state(project_dir)
        current["generation"] = int(current["generation"]) + 1
        current["updated_at"] = now_utc_iso()
        current["project"]["branch"] = git_state["branch"]
        current["project"]["head"] = git_state["head"]
        current["working_tree"] = {
            "dirty": git_state["dirty"],
            "changed_paths": git_state["changed_paths"],
            "diff_digest": git_state["diff_digest"],
            "untracked_paths": git_state["untracked_paths"],
        }
        if args.next_action is not None:
            current["next_action"] = args.next_action
        if args.status is not None:
            current["status"] = args.status
        if args.milestone:
            try:
                ms = json.loads(args.milestone)
            except json.JSONDecodeError:
                ms = {"summary": args.milestone, "status": "VERIFIED"}
            current["milestones"].append(ms)
        if args.operation:
            op = json.loads(args.operation)
            current["operations"].append(op)
        if args.risk:
            current["risks"].extend(args.risk)
        ckpt_path, digest = write_generation(tdir, current, args.event, max_generations=args.max_generations)
        print(json.dumps({"task_id": args.task_id, "generation": current["generation"], "digest": digest, "prior_health": health, "path": str(ckpt_path)}))
        return 0

    if args.cmd == "validate":
        tdir = task_dir_for(state_home, fingerprint, args.task_id)
        data, health = load_latest_valid(tdir, fingerprint)
        if data is None:
            print(json.dumps({"valid": False, "health": health, "fingerprint": fingerprint}))
            return 1
        is_exact = health == "OK"
        print(json.dumps({"valid": is_exact, "health": health, "generation": data["generation"], "status": data["status"], "fingerprint": fingerprint}))
        return 0 if is_exact else 1

    if args.cmd == "list":
        tasks = list_project_tasks(state_home, fingerprint)
        if args.json:
            print(json.dumps({"fingerprint": fingerprint, "tasks": tasks}, indent=2))
        elif not tasks:
            print(f"No checkpoints found for project fingerprint {fingerprint}.")
        else:
            for t in tasks:
                print(f"{t['task_id']}  gen={t['generation']}  status={t['status']}  health={t['health']}  {t['objective']}")
        return 0

    if args.cmd == "show":
        tdir = task_dir_for(state_home, fingerprint, args.task_id)
        data, health = load_latest_valid(tdir, fingerprint)
        if data is None:
            print(f"ERROR: {health}", file=sys.stderr)
            return 3
        if args.json:
            print(json.dumps({"health": health, "checkpoint": data}, indent=2))
        else:
            print(f"<!-- health: {health} -->")
            print(render_checkpoint_md(data))
        return 0

    if args.cmd == "export-redacted":
        tdir = task_dir_for(state_home, fingerprint, args.task_id)
        data, health = load_latest_valid(tdir, fingerprint)
        if data is None:
            print(f"ERROR: cannot export; {health}", file=sys.stderr)
            return 3
        portable = redact_obj(data, strip_paths=True)
        portable["project"]["repo_root_ref"] = "redacted-export"
        portable["session"]["transcript_ref"] = "redacted-export"
        atomic_write_bytes(args.out.resolve(), canonical_json_bytes(portable))
        print(json.dumps({"exported": str(args.out.resolve()), "health": health, "generation": portable["generation"]}))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
