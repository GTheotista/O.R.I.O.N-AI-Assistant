# ORION v2.3 — Antigravity Plugin

![ORION Banner](assets/orion-banner.jpg)

Bundled Antigravity plugin packaging **ORION v2.3.0 ("Ecosystem & Architecture")** as a single toggleable unit:

- **28 skills** (master `orion` + 14 lean process skills + 13 domain/ops/security playbooks including `architecture-diagrams`, `google-adk.md`, `llm-request-efficiency`, `claude-api-error-triage`, `presentation-drafting`, and `cloud-deploy-and-release`)
- **11 agents** (10 specialists + `orion-orchestrator`, converted to Antigravity's `subagent: true` / native `tools:` schema)
- **`rules/AGENTS.md`** (always-on UUC, Mandatory Routing Lock, Change Control, and safety rules while enabled)
- **`hooks.json` + `scripts/orion_ag_guard.py`** (hardened `PreToolUse` guard with full parity across `guard_secrets`, `guard_allowlist_tamper`, and `guard_destructive_git`)

Source repository: https://github.com/GTheotista/O.R.I.O.N-AI-Assistant

> **Python environment note:** This plugin does not bundle `.venv` or OS binaries. Use the repo's `setup.ps1 -InstallEnv -InstallApps` if you need to provision the **`data ai`** Jupyter kernel and Tesseract OCR on a new machine.
