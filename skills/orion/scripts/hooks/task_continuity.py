#!/usr/bin/env python3
"""ORION Task Continuity lifecycle hook handler (opt-in, Claude Code).

Pure standard library. Fail-safe, offline, zero network calls, zero API retries,
zero replay of UNKNOWN external operations, and zero mutation of host settings.

Supported hook events (via `--event <Name>` or payload `hook_event_name`):
- StopFailure  : log-only redacted incident record linked to latest valid checkpoint.
                 NEVER returns decision control or triggers retries.
- SessionStart : injects a compact continuation brief from the active validated
                 checkpoint for the current project (if multiple active tasks exist,
                 asks the user to pick instead of guessing silently).
- PreCompact   : emits bounded summary instructions (<= 10,000 chars) preserving
                 Task ID, objective, verified progress, and UNKNOWN ops.
                 NEVER blocks auto-compaction.
- PostCompact  : records summary metadata digest only. NEVER overwrites the
                 canonical checkpoint.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))
import task_checkpoint as tc  # noqa: E402

MAX_PRECOMPACT_CHARS = 9000


def _read_stdin_json() -> dict[str, Any]:
    raw = sys.stdin.read().strip()
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


def _project_dir_from_payload(payload: dict[str, Any]) -> Path:
    cwd = payload.get("cwd")
    if isinstance(cwd, str) and cwd.strip():
        return Path(cwd).resolve()
    return Path.cwd().resolve()


def _active_tasks(state_home: Path, fingerprint: str) -> list[dict[str, Any]]:
    tasks = tc.list_project_tasks(state_home, fingerprint)
    return [t for t in tasks if t.get("status") in ("ACTIVE", "RECOVERY_REQUIRED")]


def handle_stop_failure(payload: dict[str, Any]) -> int:
    """Log-only redacted incident capture. Never blocks, retries, or modifies repo."""
    state_home = tc.resolve_state_home()
    proj_dir = _project_dir_from_payload(payload)
    fingerprint = tc.compute_project_fingerprint(proj_dir)
    active = _active_tasks(state_home, fingerprint)

    err_type = str(payload.get("error") or "unknown")
    err_details = tc.redact_string(str(payload.get("error_details") or ""), strip_paths=True)[:1000]
    session_id = str(payload.get("session_id") or "unknown")
    incident_id = f"inc-{uuid.uuid4().hex[:12]}"

    # Distinguish INVALID_REQUEST_ONLY vs explicit HTTP 400 (D-027).
    low_details = err_details.lower()
    if "400" in low_details and ("http" in low_details or "api error" in low_details or "status" in low_details):
        status_evidence = "HTTP_400_CONFIRMED"
    elif "invalid_request" in err_type.lower():
        status_evidence = "INVALID_REQUEST_ONLY"
    else:
        status_evidence = "UNKNOWN"

    incident = {
        "schema": "orion.incident/1",
        "incident_id": incident_id,
        "ts": tc.now_utc_iso(),
        "project_fingerprint": fingerprint,
        "session_id": session_id,
        "error": tc.redact_string(err_type, strip_paths=True),
        "status_evidence": status_evidence,
        "error_details_redacted": err_details,
        "linked_tasks": [{"task_id": t["task_id"], "generation": t["generation"], "health": t["health"]} for t in active],
        "action_taken": "log_only_no_retry",
    }

    if active:
        for t in active:
            inc_dir = Path(t["dir"]) / "incidents"
            tc.atomic_write_bytes(inc_dir / f"{incident_id}.json", tc.canonical_json_bytes(incident))
            tc.append_journal(Path(t["dir"]), {"ts": incident["ts"], "event": "stop_failure", "incident_id": incident_id, "status_evidence": status_evidence})
    else:
        inc_dir = state_home / "incidents" / fingerprint
        tc.atomic_write_bytes(inc_dir / f"{incident_id}.json", tc.canonical_json_bytes(incident))

    # StopFailure intentionally emits no decision control or stdout mutation.
    return 0


def handle_session_start(payload: dict[str, Any]) -> int:
    """Inject compact continuation brief from validated project checkpoint."""
    state_home = tc.resolve_state_home()
    proj_dir = _project_dir_from_payload(payload)
    fingerprint = tc.compute_project_fingerprint(proj_dir)
    active = _active_tasks(state_home, fingerprint)
    if not active:
        return 0

    if len(active) > 1:
        ids = ", ".join(f"{t['task_id']} (gen {t['generation']})" for t in active[:5])
        msg = (
            f"ORION Task Continuity: {len(active)} active checkpoints exist for this project ({ids}). "
            "Do NOT silently pick one; ask the user which task to resume or validate first."
        )
    else:
        t = active[0]
        tdir = Path(t["dir"])
        data, health = tc.load_latest_valid(tdir, fingerprint)
        if data is None:
            msg = f"ORION Task Continuity: checkpoint '{t['task_id']}' failed validation ({health}). Recovery is BLOCKED pending user review."
        else:
            brief = tc.render_checkpoint_md(data)
            msg = f"ORION Task Continuity (health={health}, CLEAN_RESUME preferred if prior transcript is suspect):\n{brief[:2500]}"

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "SessionStart",
                    "additionalContext": msg,
                }
            }
        )
    )
    return 0


def handle_pre_compact(payload: dict[str, Any]) -> int:
    """Emit bounded compaction instructions; never block auto-compaction."""
    state_home = tc.resolve_state_home()
    proj_dir = _project_dir_from_payload(payload)
    fingerprint = tc.compute_project_fingerprint(proj_dir)
    active = _active_tasks(state_home, fingerprint)
    task_hint = ", ".join(f"{t['task_id']} (gen {t['generation']})" for t in active[:3]) if active else "none"
    instructions = (
        f"Preserve in the compaction summary: active ORION Task ID(s) [{task_hint}], "
        "primary objective (D-000), confirmed decisions, verified milestone paths and test results, "
        "open risks, any IN_PROGRESS or UNKNOWN external operations (do NOT replay), and the single next concrete action. "
        "Never include secrets, tokens, or .env contents."
    )
    print(instructions[:MAX_PRECOMPACT_CHARS])
    return 0


def handle_post_compact(payload: dict[str, Any]) -> int:
    """Record compaction summary digest only; never overwrite canonical checkpoint.json."""
    state_home = tc.resolve_state_home()
    proj_dir = _project_dir_from_payload(payload)
    fingerprint = tc.compute_project_fingerprint(proj_dir)
    summary = str(payload.get("compact_summary") or "")
    digest = hashlib.sha256(summary.encode("utf-8", errors="replace")).hexdigest()
    ts = tc.now_utc_iso()
    for t in _active_tasks(state_home, fingerprint):
        tc.append_journal(
            Path(t["dir"]),
            {
                "ts": ts,
                "event": "post_compact",
                "summary_digest": digest,
                "summary_chars": len(summary),
            },
        )
    return 0


HANDLERS = {
    "StopFailure": handle_stop_failure,
    "SessionStart": handle_session_start,
    "PreCompact": handle_pre_compact,
    "PostCompact": handle_post_compact,
}


def main() -> int:
    parser = argparse.ArgumentParser(description="ORION opt-in Task Continuity hook handler.")
    parser.add_argument("--event", choices=sorted(HANDLERS), default=None)
    args = parser.parse_args()

    try:
        payload = _read_stdin_json()
        event = args.event or str(payload.get("hook_event_name") or "")
        handler = HANDLERS.get(event)
        if handler is None:
            return 0
        return handler(payload)
    except Exception:  # noqa: BLE001 — lifecycle hooks must degrade gracefully without breaking recovery
        return 0


if __name__ == "__main__":
    sys.exit(main())
