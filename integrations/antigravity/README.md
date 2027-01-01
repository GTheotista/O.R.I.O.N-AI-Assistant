# ORION v2.2 — Antigravity Plugin

![ORION Banner](assets/orion-banner.jpg)

Bundled Antigravity plugin packaging **ORION v2.2.0 ("Hardened & Verified")** as a single toggleable unit:

- **27 skills** (master `orion` + 14 lean process skills + 12 domain/ops/security playbooks including `google-adk.md`, `llm-request-efficiency`, `claude-api-error-triage`, `presentation-drafting`, and `cloud-deploy-and-release`)
- **11 agents** (10 specialist subagents + `orion-orchestrator`, converted to Antigravity's `subagent: true` / native `tools:` schema)
- **`rules/AGENTS.md`** (always-on UUC, Mandatory Routing Lock, Change Control, and safety rules while enabled)
- **`hooks.json` + `scripts/orion_ag_guard.py`** (hardened `PreToolUse` guard with full parity across `guard_secrets`, `guard_allowlist_tamper`, and `guard_destructive_git`)

Source repository: https://github.com/GTheotista/orion-assistant

> **Python environment note:** This plugin does not bundle `.venv` or OS binaries. Use the repo's `setup.ps1 -InstallEnv -InstallApps` if you need to provision the **`data ai`** Jupyter kernel and Tesseract OCR on a new machine.
