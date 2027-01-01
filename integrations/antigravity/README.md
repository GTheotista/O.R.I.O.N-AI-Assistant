# ORION v3.0 — Antigravity Plugin

![ORION Banner](assets/orion-banner.jpg)

Bundled Antigravity plugin packaging **ORION v3.0.0 ("Solution Architecture & Blueprint")** as a single toggleable unit:

- **38 skills** (master `orion` + 14 lean process skills + 23 domain/ops/security playbooks including `solution-architecture`, `blueprint-design-and-specification`, `architecture-decision-records`, `architecture-quality-review`, `technical-feasibility-and-poc`, `requirements-traceability-and-validation`, `test-strategy-and-automation`, `threat-modeling-and-security-architecture`, `api-and-contract-governance`, `sre-and-reliability-engineering`, `architecture-diagrams`, `google-adk.md`, `llm-request-efficiency`, `claude-api-error-triage`, `presentation-drafting`, `cloud-deploy-and-release`, and `de-pipeline-and-dq/references/data-governance.md`)
- **14 agents** (13 specialists incl. `solution-architect`, `security-architect`, `qa-architect` + `orion-orchestrator`, converted to Antigravity's `subagent: true` / native `tools:` schema)
- **`rules/AGENTS.md`** (always-on UUC, Mandatory Routing Lock, Change Control, and safety rules while enabled)
- **`hooks.json` + `scripts/orion_ag_guard.py`** (hardened `PreToolUse` guard covering `read_file|edit_file|write_file|run_command|run_workflow`: per-segment analysis, PowerShell/env-dump/pathlib/concat hardening, safe `.env.example`/`.template`/`.sample`/`.dist` allowlist, and self-tamper write protection on `hooks.json` & guard scripts)
- **`scripts/check_ag_plugin.py`** (standalone Antigravity parity checker + unit test suite for `orion_ag_guard.py`)

Source repository: https://github.com/GTheotista/ORION-AI-Assistant

> **Verification honesty:** `skills/orion/scripts/orion-selfcheck.py` verifies static structure only. Behavioral evaluation logs (`eval-logs/*.json`) referenced by `skills/orion/references/behavioral-test-plan.md` live in the source repository and are **not** bundled in installed plugin copies; `35/67` scenarios remain `NOT RUN` (including `SA-01`–`SA-10`), and `eval-logs/K.json` covers the prior 11-agent roster (before `solution-architect`, `security-architect`, and `qa-architect`). Run `python -B scripts/check_ag_plugin.py` from the plugin root to verify Antigravity schema parity and guard behavior locally.
>
> **Python environment note:** This plugin does not bundle `.venv` or OS binaries. Use the repo's `setup.ps1 -InstallEnv -InstallApps` if you need to provision the **`data ai`** Jupyter kernel and Tesseract OCR on a new machine.
