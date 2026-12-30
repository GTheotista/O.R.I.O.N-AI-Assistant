<div align="center">
  <img src="assets/orion-banner.jpg" alt="ORION — Beyond Data. Beyond Intelligence. Operational Reasoning & Intelligence Optimization Network" width="100%" />

  <h1>ORION — Operational Reasoning &amp; Intelligence Optimization Network</h1>
  <p><strong><em>Beyond Data. Beyond Intelligence.</em></strong></p>
  <p><strong>Engineering Intelligence Edition · Release <code>v2.1.0</code> ("Hardened &amp; Multi-Target")</strong></p>

  <p>
    <img src="https://img.shields.io/badge/release-v2.1.0-0ea5e9?style=flat-square" alt="Release v2.1.0" />
    <img src="https://img.shields.io/badge/skills-27_(14_process_%2B_12_domain_%2B_master)-2563eb?style=flat-square" alt="27 Skills" />
    <img src="https://img.shields.io/badge/agents-11_specialists-1d4ed8?style=flat-square" alt="11 Specialist Agents" />
    <img src="https://img.shields.io/badge/self--check-74_pass_%2F_0_fail-16a34a?style=flat-square" alt="Self-check green" />
    <img src="https://img.shields.io/badge/tests-18%2F18_repo--root_suite-16a34a?style=flat-square" alt="Repo-root tests passed" />
    <img src="https://img.shields.io/badge/audit-90.1%2F100-16a34a?style=flat-square" alt="Audit 90.1/100" />
    <img src="https://img.shields.io/badge/python-3.11%2B_(data_ai_kernel)-f59e0b?style=flat-square" alt="Python 3.11+" />
  </p>
</div>

---

## Overview

**ORION** is a prompt-based, safety-hardened technical orchestration system designed for **AI Engineers, Data Scientists, ML Engineers, Business Analysts, Data Engineers, and Software Engineers**. It has no daemon and no opaque database — everything runs transparently from versioned Markdown contracts, Python guard hooks, and a reproducible **`data ai`** Jupyter environment.

### What Makes v2.0 Different
- **Process Lean, Domain Deep:** consolidated 21 overlapping workflow micro-skills into **14 lean process skills**, and added **8 deep domain & security playbooks** (RAG/Eval, Agents/MCP + **Google ADK**, EDA/Statistics/Causal, ML Lifecycle, KPI/SQL Analytics, Executive Storytelling/Specs, Data Pipelines/DQ, and Trail of Bits–inspired Security Review).
- **Mandatory Routing Lock:** once `/orion` is invoked, it **cannot silently fall back to bare default model behavior** — it explicitly loads the matching `SKILL.md` and dispatches the matching specialist agent (or explicitly discloses inline fallback when the host cannot spawn subagents).
- **Deterministic Guardrails (`PreToolUse` Hooks):** closes real runtime failures with pure-stdlib Python hooks covering `Read|Edit|Write|MultiEdit|Grep|Bash|PowerShell` (secret/env protection, anti-allowlist-tamper, destructive Git guard).
- **62% Smaller Always-Loaded Master Skill:** `skills/orion/SKILL.md` is **~3,365 estimated tokens** (down from ~8,824).
- **Unified `data ai` Python/Jupyter Environment:** 171 pinned packages in `requirements-data-ai.lock.txt` — covering documents (PDF/DOCX/PPTX/XLSX/OCR), analytics/ML (`pandas`, `polars`, `duckdb`, `statsmodels`, `scikit-learn`, `xgboost`, `lightgbm`), visualization, `google-adk`, `langgraph`, `openai`, `mcp`, `pytest`, `pip-audit`, and `ruff`.

---

## Architecture

```mermaid
flowchart TD
    U["User: /orion or /orion &lt;objective&gt;"] --> M["skills/orion/SKILL.md<br/>(UUC · Gates · Mandatory Routing Lock)"]
    M --> H["PreToolUse Guard Hooks<br/>(secrets · allowlist · destructive Git)"]
    M --> P["14 Lean Process Skills<br/>(plan-and-execute · agent-dispatch · code-review-cycle · git-workflow · ...)"]
    M --> D["8 Domain &amp; Security Playbooks<br/>(AI/RAG/ADK/MCP · DS · ML · BA/SQL/Memo · DE/DQ · Security)"]
    M --> A["10 Specialist Agents<br/>(business-analyst · data-scientist · ml-engineer · ai-engineer · data-engineer · software-engineer · research-analyst · quality-reviewer · git-release-manager · orion-orchestrator)"]
    D --> K["Unified 'data ai' Kernel (.venv)<br/>+ Tesseract OCR + Graphify CLI/MCP"]
```

---

## Quick Start (One-Command Setup)

### 1. Clone the repository
```bash
git clone https://github.com/GTheotista/orion-assistant.git
cd orion-assistant
```

### 2. Preview first (`dry-run` — writes nothing)
**Windows (PowerShell 5.1+):**
```powershell
.\setup.ps1 -Scope global -CleanLegacy -InstallHooks -InstallEnv -InstallApps -DryRun
```
**macOS / Linux / Git Bash:**
```bash
bash ./setup.sh --scope global --clean-legacy --install-hooks --install-env --install-apps --dry-run
```

### 3. Full Install (Claude Code + Hooks + `data ai` Kernel + Tesseract OCR)
**Windows (PowerShell):**
```powershell
.\setup.ps1 -Scope global -CleanLegacy -InstallHooks -InstallEnv -InstallApps
```
**macOS / Linux:**
```bash
bash ./setup.sh --scope global --clean-legacy --install-hooks --install-env --install-apps
```

### Common Installer Flags

| Flag (PowerShell / bash) | What it does |
|---|---|
| `-Scope global\|project` / `--scope` | Install into `~/.claude/` (global) or `<TargetDir>/.claude/` (project) |
| `-Target claude\|antigravity\|gemini\|codex\|cursor\|all` / `--target` | Install for Claude Code, **Antigravity plugin**, **Gemini CLI**, **Codex CLI**, Cursor, or all targets at once |
| `-CleanLegacy` / `--clean-legacy` | Moves superseded v1 skills & `project-context-analyst.md` into a timestamped backup folder (never permanently deletes) |
| `-InstallHooks` / `--install-hooks` | Safely merges the 3 `PreToolUse` safety hooks into `settings.json` after creating a backup (preserves existing keys) |
| `-InstallEnv` / `--install-env` | Creates `.venv` (prefers `uv`), installs pinned `requirements-data-ai.lock.txt`, and registers Jupyter kernel **`data ai`** |
| `-UseFloating` / `--use-floating` | Install from unpinned `requirements-data-ai.txt` instead of the lockfile |
| `-InstallApps` / `--install-apps` | Checks/installs **Tesseract OCR** (`winget` / `brew` / `apt-get`) and probes **Graphify CLI** |
| `-DryRun` / `--dry-run` | Prints every planned action without touching disk |

---

## Multi-Tool Compatibility (Claude Code & Others)

| Tool | Support | How It Loads ORION |
|---|---|---|
| **Claude Code CLI / IDE** | **Full native** | 23 skills in `.claude/skills/`, 10 agents in `.claude/agents/`, `PreToolUse` hooks in `settings.json`, plus `CLAUDE.md` bootstrap |
| **Antigravity** | **Native plugin** | `-Target antigravity` builds a toggleable plugin (`integrations/antigravity/build_plugin.py`) at `~/.gemini/config/plugins/orion/` (global) or `<project>/.agents/plugins/orion/` (project) with 23 skills, 10 adapted subagents, `rules/AGENTS.md`, and `PreToolUse` `hooks.json` |
| **Gemini CLI** | Skills + `GEMINI.md` | `-Target gemini` copies 23 skills to `~/.gemini/skills/` (or `<project>/.gemini/skills/`) and creates `GEMINI.md` if absent |
| **Codex CLI** | Skills + `AGENTS.md` | `-Target codex` copies 23 skills to `~/.codex/skills/` (or `<project>/.codex/skills/`) and creates `AGENTS.md` if absent |
| **Cursor** | Bootstrap rule | `-Target cursor` writes `.cursor/rules/orion.mdc` pointing to ORION skills, agents, and mandatory routing lock |

> **Keeping `/orion` Active (Never Bare Default Model):**
> 1. Always keep `CLAUDE.md` (for Claude Code) or `AGENTS.md` (for other tools) in your repo root so the session reads the **Mandatory Routing Lock**.
> 2. Start sessions with **`/orion <objective>`** (skips menu, goes straight to UUC) or **`/orion`** (opens the interactive Command Center).
> 3. After UUC confirmation, ORION explicitly names which `SKILL.md` it loaded and dispatches the matching specialist agent with all 10 task-packet fields — or discloses `Dispatch unavailable — applying <agent> contract inline` if the runtime lacks subagent spawning.

---

## Unified `data ai` Jupyter Kernel & Apps

After running `-InstallEnv` / `--install-env`:
- **Virtual environment:** `.venv/` (171 pinned packages in `requirements-data-ai.lock.txt`).
- **Jupyter / VS Code Notebook kernel:** select **`data ai`** (`data-ai`).
- **Key libraries included:**
  - **AI & Agents:** `google-adk 2.17.1`, `google-genai 3.12.0`, `langgraph 1.3.6`, `langchain-core 1.9.6`, `openai 3.76.1`, `mcp 2.4.1`, `pydantic 2.14.4`, `python-dotenv 1.2.4`
  - **Data, Stats & ML:** `pandas 3.1.2`, `polars 2.2.0`, `numpy 2.4.6`, `pyarrow 27.0.0`, `duckdb 2.0.1`, `scipy 1.17.1`, `statsmodels 0.15.0`, `scikit-learn 1.9.1`, `xgboost 3.2.0`, `lightgbm 4.7.0`
  - **Visualization:** `matplotlib 3.11.2`, `seaborn 0.13.2`, `plotly 7.3.0`
  - **Document Intelligence & OCR:** `pymupdf 2.3`, `pypdf 7.4.2`, `pdfplumber 0.11.11`, `python-docx 1.2.0`, `python-pptx 1.0.2`, `openpyxl 3.1.5`, `pillow 13.0.0`, `pytesseract 0.3.13` *(+ Tesseract OCR binary via `-InstallApps`)*
  - **Quality & Security:** `pytest 9.2.0`, `pip-audit 2.10.1`, `ruff 0.17.8`, `ipykernel 7.4.0`

### Optional: Graphify CLI & MCP
ORION drives **Graphify** (`0.9.97` verified) through its CLI via the `graphify-project-mapping` skill. To optionally register `graphify-mcp` in Claude Code user config:
```bash
claude mcp add --scope user graphify -- "<PATH_TO>/graphify-mcp.exe"
```
Then open Claude Code inside a trusted folder and run `/mcp` to verify the live handshake.

---

## Verified Inventory & Roster

### 10 Specialist Agents (`agents/`)
| Agent | Tool Boundary | Focus & Playbooks |
|---|---|---|
| `orion-orchestrator` | Full (spawns subagents) | UUC, gates, routing lock, integration, final delivery |
| `business-analyst` | `Read, Grep, Glob, Bash, Write, Edit` | KPI tree, SQL cohort/funnel/RFM, ROI, exec memos, BRD/PRD/BI, **+ PDF/DOCX/PPTX/OCR** |
| `data-scientist` | `Read, Grep, Glob, Bash, Write, Edit` | EDA, leakage checks, A/B power/SRM, causal DAG/estimand, uncertainty |
| `ml-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Leakage-safe training, baseline-first, model cards, drift, rollback |
| `ai-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Prompting, RAG/eval, agents, LangGraph, **Google ADK**, MCP Builder |
| `data-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | ETL/ELT, warehouse SQL, idempotency, DQ gates, lineage, backfill |
| `software-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Application code, APIs, integrations, tooling, TDD |
| `research-analyst` | `Read, Grep, Glob, Bash, WebFetch, WebSearch` | Source-grounded research, comparisons, dated citations |
| `quality-reviewer` | `Read, Grep, Glob, Bash` *(read-only)* | Independent diff, acceptance criteria, and security review |
| `git-release-manager` | `Read, Grep, Glob, Bash` *(Git-only)* | Preflight, fetch, fast-forward sync, scoped commit, push |

All 10 agents are **model-agnostic** (they inherit whichever model is active in your runtime/session) and enforce the **10-field Task-Packet Gate**, **`Credentials`**, **`Denied commands` (anti-wrapper / fail-fast)**, and **`Untrusted content`** clauses.

### 23 Skills (`skills/`)
- **Master (1):** `orion`
- **Domain & Security Playbooks (8):** `ai-rag-and-eval`, `ai-agent-and-mcp` *(+ `references/google-adk.md`)*, `ds-eda-and-statistics`, `ml-experiment-lifecycle`, `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `de-pipeline-and-dq`, `security-review`
- **Lean Process Skills (14):** `karpathy-engineering-principles`, `plan-and-execute`, `agent-dispatch`, `code-review-cycle`, `git-workflow`, `context-and-token-budget`, `graphify-project-mapping`, `project-document-intelligence`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`, `writing-skills`, `claude-code-auth`, `agent-workflow-diagnostics`

---

## Verification & Honesty Matrix

Run the full release check anytime (also runs automatically in `.github/workflows/ci.yml`):
```bash
python -B skills/orion/scripts/verify-release.py
```

| Check | Status |
|---|---|
| Structural self-check (`orion-selfcheck.py`) | **63 checks, 62 pass, 0 fail, 1 warn** (26 scenarios `NOT RUN`) |
| Repo-root guard vector & contract tests (`tests/`) | **All pass** (`Read\|Edit\|Write\|MultiEdit\|Grep\|Bash\|PowerShell`, Antigravity parity, fail-closed, SHA-256 manifests) |
| `SKILL.md` budget | **~3,365 est. tokens** (limit 4,096) |
| Live behavioural scenarios (54 H3) | **12 `VERIFIED` · 14 `PARTIAL` · 0 `FAIL` · 2 `INVALID` · 26 `NOT RUN`** (`H`, `J`, `GF-04`, `CT-08`, and `K v2` 10/10 agents verified live) |
| Vector / semantic index & persistent memory | **`NOT PROVISIONED`** (design-only in `hybrid-knowledge-engine.md`) |

See [`skills/orion/references/roadmap.md`](skills/orion/references/roadmap.md) and [`skills/orion/references/behavioral-test-plan.md`](skills/orion/references/behavioral-test-plan.md) for full evidence.

---

## Repository Structure

```text
orion/
├── assets/orion-banner.jpg          # Branding banner
├── agents/                          # 10 specialist subagent definitions
├── skills/                          # Master 'orion' + 14 process + 8 domain/security skills
│   └── orion/scripts/
│       ├── orion-selfcheck.py       # Structural & security-clause validator
│       ├── verify-release.py        # Self-check + hook tests + token budget + manifest
│       ├── install.ps1 / install.sh # Core skills/agents copier
│       └── hooks/                   # PreToolUse deterministic guard hooks + unit tests
├── setup.ps1 / setup.sh             # One-command setup (Claude/Cursor/Codex/Antigravity + env + apps)
├── CLAUDE.md / AGENTS.md            # Always-on routing lock bootstraps
├── requirements-data-ai.txt         # Human-readable dependency list
├── requirements-data-ai.lock.txt    # 171 pinned packages for reproducible installs
├── CHANGELOG.md / SECURITY.md
└── .github/workflows/ci.yml         # Automated release verification CI
```

## Contributing & Security

- Report security issues or unsafe defaults privately — see [`SECURITY.md`](SECURITY.md).
- For CLI helpers, multi-target installer flags, opt-in Task Continuity hooks, and external add-ons (`memora`, `graphify`), see [`readme-add-on.md`](readme-add-on.md).
- For the latest objective quality, continuity, and overlap audit, see [`Audit.md`](Audit.md).
- Never commit `.env*`, API keys, tokens, personal paths, `.venv/`, `_archive/`, or `graphify-out/`.

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 G. Theotista. Optional external companions (such as Memora, AGPL-3.0) are **not** vendored or distributed with this repository.
