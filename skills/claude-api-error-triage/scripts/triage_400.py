#!/usr/bin/env python3
"""Deterministic, offline, advisory classifier for Claude/Anthropic API errors.

Standard library only. Zero network I/O, zero subprocesses, zero file writes,
zero environment mutation. Refuses `.env*` paths and primarily-secret payloads.

Exit codes:
    0  classified (including UNKNOWN and non-400 routed statuses)
    1  internal error
    2  usage error
    3  empty, unreadable, or oversized input
    4  rejected secret payload or forbidden `.env*` path
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

VERSION = "2.1.0"
MAX_INPUT_BYTES = 262_144

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
HTTP_STATUS_RE = re.compile(r"\b(?:HTTP[/\s]*|API\s*Error[:\s]*|status(?:_code)?[\"']?\s*[:=]\s*)([45]\d{2})\b", re.I)
REQ_ID_RE = re.compile(r"\b(req_[A-Za-z0-9]{10,})\b")

SECRET_REDACT_PATS = (
    re.compile(r"sk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"ghp_[A-Za-z0-9]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{12,}"),
    re.compile(r"(?i)((?:api[_-]?key|token|password|secret)[\"']?\s*[:=]\s*[\"']?)[^\s\"',;}]{8,}"),
)
DOT_ENV_NAME_RE = re.compile(r"(?:^|[\\/])\.env(?:\*|\.[A-Za-z0-9._*-]+)?$", re.I)

NON_400_ROUTES = {
    401: "claude-code-auth",
    403: "claude-code-auth",
    413: "context-and-token-budget",
    429: "rate-limit-or-workspace-limit",
}

RULES = (
    ("R-A1", "A", "HIGH", re.compile(r"anthropic-beta", re.I), re.compile(r"(?:unsupported|unknown|invalid|rejected|unexpected)[^\n]{0,40}beta|beta[^\n]{0,40}(?:unsupported|unknown|invalid|rejected)", re.I)),
    ("R-A2", "A", "LOW", re.compile(r"anthropic-beta", re.I), None),
    ("R-B1", "B", "HIGH", re.compile(r"unexpected\s+tool_use_id\s+found\s+in\s+tool_result", re.I), None),
    ("R-B2", "B", "MEDIUM", re.compile(r"tool_result", re.I), re.compile(r"(?:orphan|compaction|missing\s+tool_use|no\s+matching\s+tool_use)", re.I)),
    ("R-C1", "C", "HIGH", re.compile(r"(?:unexpected\s+role|messages\.\d+\b|invalid\s+content\s+block|advisor\s+tool\s+result\s+content\s+could\s+not\s+be\s+processed|thinking\s+block[^\n]{0,40}signature)", re.I), None),
    ("R-C2", "C", "MEDIUM", re.compile(r"(?:voice|dictat\w+|transcript)", re.I), re.compile(r"(?:malformed|empty|invalid|corrupt)", re.I)),
    ("R-D1", "D", "HIGH", re.compile(r"(?:tool\s+use\s+concurrency\s+issues|duplicate\s+tool_use\s+id|non-unique\s+tool_use)", re.I), None),
    ("R-D2", "D", "MEDIUM", re.compile(r"(?:tool_use|tool_result)", re.I), re.compile(r"(?:out[- ]of[- ]order|without\s+immediately\s+following|missing\s+tool_result)", re.I)),
    ("R-E1", "E", "HIGH", re.compile(r"(?:unsupported[^\n]{0,40}(?:prefill|thinking|effort|tool_choice|tool\s+type)|assistant\s+prefill\s+is\s+not\s+supported|model\s+does\s+not\s+support)", re.I), None),
    ("R-F1", "F", "HIGH", re.compile(r"(?:spend\s+limit|specified\s+api\s+usage\s+limit|organization[^\n]{0,30}usage\s+limit|workspace[^\n]{0,30}spend\s+limit)", re.I), None),
)

CONF_RANK = {"HIGH": 3, "MEDIUM": 2, "LOW": 1, "UNKNOWN": 0}


def normalize_text(raw: str) -> str:
    clean = raw.encode("utf-8", errors="replace").decode("utf-8", errors="replace")
    clean = ANSI_RE.sub("", clean)
    clean = CONTROL_RE.sub(" ", clean)
    clean = unicodedata.normalize("NFKC", clean)
    return re.sub(r"\s+", " ", clean).strip()


def redact_secrets(text: str) -> tuple[str, int]:
    count = 0
    out = text
    for pat in SECRET_REDACT_PATS:
        def _repl(m: re.Match[str]) -> str:
            nonlocal count
            count += 1
            if m.lastindex:
                return m.group(1) + "[REDACTED]"
            return "[REDACTED]"
        out = pat.sub(_repl, out)
    return out, count


def is_primarily_secret(raw: str, redactions: int) -> bool:
    stripped = raw.strip()
    if not stripped:
        return False
    if redactions >= 1 and len(stripped) < 120:
        if re.fullmatch(r"(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._~+/=-]{12,})", stripped, re.I):
            return True
    return False


def parse_json_fields(text: str) -> tuple[int | None, str | None, str | None, str]:
    http_status: int | None = None
    error_type: str | None = None
    request_id: str | None = None
    match_text = text
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        if isinstance(data.get("status"), int):
            http_status = data["status"]
        elif isinstance(data.get("status_code"), int):
            http_status = data["status_code"]
        req = data.get("request_id")
        if isinstance(req, str) and req:
            request_id = req
        err = data.get("error")
        if isinstance(err, dict):
            if isinstance(err.get("type"), str):
                error_type = err["type"]
            if isinstance(err.get("message"), str):
                match_text = f"{error_type or ''} {err['message']}".strip()
        elif isinstance(err, str):
            error_type = err
    if http_status is None:
        m = HTTP_STATUS_RE.search(text)
        if m:
            http_status = int(m.group(1))
    if request_id is None:
        rm = REQ_ID_RE.search(text)
        if rm:
            request_id = rm.group(1)
    if error_type is None and re.search(r"\binvalid_request(?:_error)?\b", text, re.I):
        error_type = "invalid_request"
    return http_status, error_type, request_id, match_text


def classify(raw_text: str) -> tuple[int, dict]:
    norm = normalize_text(raw_text)
    redacted, redaction_count = redact_secrets(norm)
    if is_primarily_secret(norm, redaction_count):
        return 4, {"error": "rejected: payload is primarily credential material"}

    http_status, error_type, request_id, match_text = parse_json_fields(redacted)

    if http_status == 400:
        status_evidence = "HTTP_400_CONFIRMED"
    elif http_status is not None:
        status_evidence = f"HTTP_{http_status}_CONFIRMED"
    elif error_type and "invalid_request" in error_type.lower():
        status_evidence = "INVALID_REQUEST_ONLY"
    else:
        status_evidence = "UNKNOWN"

    route_to: str | None = None
    if http_status in NON_400_ROUTES:
        route_to = NON_400_ROUTES[http_status]
    elif http_status is not None and 500 <= http_status <= 599:
        route_to = "systematic-debugging"

    matched_rules: list[str] = []
    cat_best: dict[str, tuple[str, str]] = {}
    for rule_id, cat, conf, pat1, pat2 in RULES:
        if pat1.search(match_text) and (pat2 is None or pat2.search(match_text)):
            matched_rules.append(rule_id)
            if cat not in cat_best or CONF_RANK[conf] > CONF_RANK[cat_best[cat][0]]:
                cat_best[cat] = (conf, rule_id)

    if route_to:
        category = "NON_400_ROUTED"
        confidence = "HIGH"
        ambiguous_with: list[str] = []
        recovery_path = "BLOCKED"
    elif not cat_best:
        category = "UNKNOWN"
        confidence = "UNKNOWN"
        ambiguous_with = []
        recovery_path = "BLOCKED"
    else:
        # Category F requires HTTP 400 confirmation to claim HIGH confidence.
        if "F" in cat_best and status_evidence != "HTTP_400_CONFIRMED":
            cat_best["F"] = ("LOW", cat_best["F"][1])
        ranked = sorted(cat_best.items(), key=lambda kv: (-CONF_RANK[kv[1][0]], kv[0]))
        top_conf = ranked[0][1][0]
        tied = [cat for cat, (conf, _) in ranked if conf == top_conf]
        category = ranked[0][0]
        confidence = top_conf
        ambiguous_with = [c for c in tied if c != category]
        if category == "B" and "D" in cat_best and "D" not in ambiguous_with:
            ambiguous_with.append("D")
        elif category == "D" and "B" in cat_best and "B" not in ambiguous_with:
            ambiguous_with.append("B")
        # Only confirmed 400 stays HIGH; otherwise downgrade one step.
        if status_evidence != "HTTP_400_CONFIRMED" and confidence == "HIGH":
            confidence = "MEDIUM"
        if category in ("B", "C"):
            recovery_path = "CLEAN_RESUME"
        elif category == "D":
            recovery_path = "REWIND"
        elif category in ("A", "E", "F"):
            recovery_path = "BLOCKED"
        else:
            recovery_path = "BLOCKED"

    excerpt = redacted[:240]
    result = {
        "schema": "orion.claude-api-error-triage/2",
        "http_status": http_status,
        "status_evidence": status_evidence,
        "error_type": error_type or "UNKNOWN",
        "request_id": request_id or "unavailable",
        "category": category,
        "confidence": confidence,
        "matched_rules": matched_rules,
        "ambiguous_with": sorted(set(ambiguous_with)),
        "route_to": route_to,
        "recovery_path": recovery_path,
        "redacted_signal": excerpt,
        "redaction_count": redaction_count,
        "contains_replacement_char": "\ufffd" in raw_text,
        "advisory_only": True,
    }
    return 0, result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic offline advisory classifier for Claude/Anthropic API errors.",
        epilog="Exit codes: 0=classified, 1=internal error, 2=usage error, 3=empty/unreadable/oversized, 4=secret payload or .env path rejected.",
    )
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--text", help="Inline error text (prefer --stdin to avoid shell history leakage)")
    src.add_argument("--file", type=Path, help="Path to sanitized log file (refuses .env* paths)")
    src.add_argument("--stdin", action="store_true", help="Read error text from stdin")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--no-color", action="store_true", help="Reserved flag (output is always plain text)")
    parser.add_argument("--version", action="store_true", help="Print classifier version")
    args = parser.parse_args()

    if args.version:
        print(f"triage_400.py {VERSION}")
        return 0

    try:
        if args.file is not None:
            if DOT_ENV_NAME_RE.search(str(args.file)):
                print("ERROR: refusing to read .env* file path", file=sys.stderr)
                return 4
            if not args.file.is_file():
                print(f"ERROR: file not found: {args.file}", file=sys.stderr)
                return 3
            raw_bytes = args.file.read_bytes()
            if len(raw_bytes) > MAX_INPUT_BYTES:
                print("ERROR: input exceeds maximum allowed size", file=sys.stderr)
                return 3
            raw_text = raw_bytes.decode("utf-8", errors="replace")
        elif args.text is not None:
            if len(args.text.encode("utf-8", errors="replace")) > MAX_INPUT_BYTES:
                print("ERROR: input exceeds maximum allowed size", file=sys.stderr)
                return 3
            raw_text = args.text
        elif args.stdin:
            raw_bytes = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
            if len(raw_bytes) > MAX_INPUT_BYTES:
                print("ERROR: input exceeds maximum allowed size", file=sys.stderr)
                return 3
            raw_text = raw_bytes.decode("utf-8", errors="replace")
        else:
            parser.print_usage(sys.stderr)
            return 2

        if not raw_text.strip():
            print("ERROR: empty input", file=sys.stderr)
            return 3

        rc, payload = classify(raw_text)
        if rc != 0:
            print(f"ERROR: {payload.get('error', 'rejected')}", file=sys.stderr)
            return rc

        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print(f"Status evidence : {payload['status_evidence']}")
            print(f"Category        : {payload['category']} (confidence={payload['confidence']})")
            print(f"Matched rules   : {', '.join(payload['matched_rules']) or 'none'}")
            print(f"Ambiguous with  : {', '.join(payload['ambiguous_with']) or 'none'}")
            if payload["route_to"]:
                print(f"Route to        : {payload['route_to']}")
            print(f"Recovery path   : {payload['recovery_path']}")
            print(f"Redacted signal : {payload['redacted_signal']}")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"INTERNAL ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
