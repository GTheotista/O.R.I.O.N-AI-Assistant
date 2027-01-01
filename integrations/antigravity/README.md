# ORION v2.3 — Antigravity Plugin

![ORION Banner](assets/orion-banner.jpg)

Bundled Antigravity plugin packaging **ORION v2.3.0 ("Ecosystem & Architecture")** as a single toggleable unit:

- **28 skills** (master `orion` + 14 lean process skills + 13 domain/ops/security playbooks including `architecture-diagrams`, `google-adk.md`, `llm-request-efficiency`, `claude-api-error-triage`, `presentation-drafting`, and `cloud-deploy-and-release`)
- **11 agents** (10 specialists + `orion-orchestrator`, converted to Antigravity's `subagent: true` / native `tools:` schema)
- **`rules/AGENTS.md`** (always-on UUC, Mandatory Routing Lock, Change Control, and safety rules while enabled)
- **`hooks.json` + `scripts/orion_ag_guard.py`** (hardened `PreToolUse` guard covering `read_file|edit_file|write_file|run_command|run_workflow`: per-segment analysis, PowerShell/env-dump/pathlib/concat hardening, safe `.env.example`/`.template`/`.sample`/`.dist` allowlist, and self-tamper write protection on `hooks.json` & guard scripts)
- **`scripts/check_ag_plugin.py`** (standalone Antigravity parity checker + unit test suite for `orion_ag_guard.py`)

Source repository: https://github.com/GTheotista/O.R.I.O.N-AI-Assistant

> **Verification honesty:** `skills/orion/scripts/orion-selfcheck.py` verifies static structure only. Behavioral evaluation logs (`eval-logs/*.json`) referenced by `skills/orion/references/behavioral-test-plan.md` live in the source repository and are **not** bundled in installed plugin copies; 25/57 scenarios remain `NOT RUN`. Run `python -B scripts/check_ag_plugin.py` from the plugin root to verify Antigravity schema parity and guard behavior locally.
>
> **Python environment note:** This plugin does not bundle `.venv` or OS binaries. Use the repo's `setup.ps1 -InstallEnv -InstallApps` if you need to provision the **`data ai`** Jupyter kernel and Tesseract OCR on a new machine.
