# ORION v2.0 — Antigravity Plugin

![ORION Banner](assets/orion-banner.jpg)

Bundled Antigravity plugin packaging **ORION v2.0.0 ("Process Lean, Domain Deep")** as a single toggleable unit:

- **23 skills** (master `orion` + 14 lean process skills + 8 domain/security playbooks including `google-adk.md`)
- **10 specialist subagents** (converted to Antigravity's `subagent: true` / native `tools:` schema)
- **`rules/AGENTS.md`** (always-on UUC, Mandatory Routing Lock, Change Control, and safety rules while enabled)
- **`hooks.json` + `scripts/orion_ag_guard.py`** (deterministic `PreToolUse` guard blocking `.env*`/secret reads, host config writes, and destructive/blanket Git commands)

Source repository: https://github.com/GTheotista/orion-assistant

> **Python environment note:** This plugin does not bundle `.venv` or OS binaries. Use the repo's `setup.ps1 -InstallEnv -InstallApps` if you need to provision the **`data ai`** Jupyter kernel and Tesseract OCR on a new machine.
