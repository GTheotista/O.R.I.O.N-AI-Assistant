<div align="center">
  <img src="assets/orion-banner.jpg" alt="ORION — Beyond Data. Beyond Intelligence. Operational Reasoning & Intelligence Optimization Network" width="100%" />

  <h1>ORION — Operational Reasoning &amp; Intelligence Optimization Network</h1>
  <p><strong><em>Beyond Data. Beyond Intelligence.</em></strong></p>
  <p><strong>Engineering Intelligence Edition · Release <code>v2.3.0</code> ("Ecosystem &amp; Architecture")</strong></p>

  <p>
    <img src="https://img.shields.io/badge/release-v2.3.0-0ea5e9?style=flat-square" alt="Release v2.3.0" />
    <img src="https://img.shields.io/badge/skills-28_(14_process_%2B_13_domain%2Fops_%2B_master)-2563eb?style=flat-square" alt="28 Skills" />
    <img src="https://img.shields.io/badge/agents-11_(10_specialists_%2B_orchestrator)-1d4ed8?style=flat-square" alt="11 Agents" />
    <img src="https://img.shields.io/badge/verify--release-fail--closed_default-16a34a?style=flat-square" alt="Fail-closed release verifier" />
    <img src="https://img.shields.io/badge/python-3.11%2B_(data_ai_kernel)-f59e0b?style=flat-square" alt="Python 3.11+" />
  </p>
</div>

---

## Overview

**ORION** is a prompt-based, safety-hardened technical orchestration system designed for **AI Engineers, Data Scientists, ML Engineers, Business Analysts, Data Engineers, Platform Engineers, and Software Engineers**. It has no daemon and no opaque database — everything runs transparently from versioned Markdown contracts, deterministic Python `PreToolUse` guard hooks, and a reproducible **`data ai`** Jupyter environment.

### Key Highlights in `v2.3.0`
- **Zero-Overlap Ecosystem Upgrades for Data, AI & Infra (`references/ecosystem-comparison.md`):**
  - **New skill `architecture-diagrams`** *(from Archify)*: deterministic typed JSON IR → self-contained, XSS-escaped interactive HTML/SVG (`architecture`, `etl_flow`, `rag_agent_flow`, `erd`, `sequence`, `state`) with dark/light toggle, search, and path highlight — pure Python stdlib, zero CDN/network.
  - **New template `templates/adr.md`** *(from BMAD / Matt Pocock)*: durable Architecture Decision Records for Data/AI/Infra trade-offs across sessions.
  - **Targeted non-overlapping extensions:** opt-in `action-first` / `terse` Response Modes in `context-and-token-budget` *(I Have ADHD + Caveman, hard safety exclusions)*; dual-axis *Spec vs Standards* review in `code-review-cycle` and *retro → automated check* in `agent-workflow-diagnostics` *(Matt Pocock)*; *Over-Engineering & Tech-Debt Audit* in `karpathy-engineering-principles` *(Ponytail)*; *fresh-context handoff* in `agent-dispatch` *(GSD)*. Optional external **Headroom** & **Claude-Mem** documented in [`docs/add-ons.md`](docs/add-ons.md) (non-vendor, default OFF).
- **Hardened Deterministic Guardrails (from `v2.2.0` / Part E):**
  - `guard_secrets.py` & `orion_ag_guard.py`: blocks recursive `grep -r` / `rg` over broad directories (`.`, `..`, `/`, `~`, wildcards), normalizes leading `glob` wildcards (`*.env`, `*settings.json`) and bare host-dir reads (`.claude`, `.gemini/config`), and expands credential-file detection (`.npmrc`, `.aws/credentials`, `token.json`, `secret(s).yaml`, `vault.yaml`, `client_secret*.json`, `gcloud-service-key.json`, `*.pem/*.key/*.p12/*.pfx`).
  - `guard_allowlist_tamper.py`: switched to a **write-intent predicate** (closes `perl -pi`, `sed --in-place`, `ruby -pi`, `os.replace`, `shutil.copy`, `ln -sf`, `open(..., 'wb'|'w+')` against `settings.json` / `settings.local.json`).
  - `guard_destructive_git.py`: token-based segment splitting on `;`, `&&`, `||`, `|`, `\n` plus wildcard `git add ./*` and `checkout`/`restore` targeting `.`/`./`/`..`/`../`.
  - `extract_documents.py --strict`: exits `1` on missing input paths and records `missing_paths` in `manifest.json`.
- **Fail-Closed Release Verification:** `skills/orion/scripts/verify-release.py` now **fails closed by default** when `tests/` or pinned SHA-256 manifests are missing or execute `0` tests. Pass `--installed-copy` when verifying an installed copy (e.g., `~/.claude`) without repo-root `tests/`, or `--allow-skipped` explicitly. CRLF→LF hash normalization is preserved for cross-platform Windows/Linux parity.
- **Stronger Agent & Protocol Integrity (Parts A–D):**
  - `orion-selfcheck.py` enforces byte-identical core task-packet gate blocks across all 11 agents (`agents.gate_block_uniform`), forbids hardcoded stale release versions in `orion-orchestrator.md`, and checks `eval-logs/*.json` artifacts on both `VERIFIED` and `PARTIAL` scenarios.
  - All 11 agents enforce checking against the canonical 10-field list (`D-13`) and returning all 9 `Agent report` elements (`D-04`).
  - `task-brief.md` removes `UUC = NOT REQUIRED` (`B-01`); `execution-protocol.md` and `permission-security.md` carry explicit standing-preference precedence and action classes (`B-02`/`S-01`); `SKILL.md` adds UUC repeat-limit fail-safe (`U-03`).
- **Process Lean, Domain Deep:** **28 skills** (master `orion` + **14 process** + **13 domain/ops/security** playbooks) and **11 model-agnostic agents** (10 specialists + `orion-orchestrator`).
- **Unified `data ai` Python/Jupyter Environment:** 171 pinned packages in `requirements-data-ai.lock.txt`.

---

## Architecture

```mermaid
flowchart TD
    U["User: /orion or /orion &lt;objective&gt;"] --> M["skills/orion/SKILL.md<br/>(UUC · Gates · Mandatory Routing Lock)"]
    M --> H["PreToolUse Guard Hooks<br/>(secrets · allowlist · destructive Git)"]
    M --> P["14 Lean Process Skills<br/>(plan-and-execute · agent-dispatch · code-review-cycle · git-workflow · ...)"]
    M --> D["12 Domain, Ops &amp; Security Playbooks<br/>(AI/RAG/ADK/MCP/LLM-Cost/400-Triage · DS · ML · BA/SQL/Memo/PPTX · DE/DQ · Cloud Run · Security)"]
    M --> A["11 Agents (10 Specialists + Orchestrator)<br/>(business-analyst · data-scientist · ml-engineer · ai-engineer · data-engineer · platform-engineer · software-engineer · research-analyst · quality-reviewer · git-release-manager · orion-orchestrator)"]
    D --> K["Unified 'data ai' Kernel (.venv)<br/>+ Tesseract OCR + Graphify CLI/MCP"]
```

---

## Quick Start (One-Command Setup)

### 1. Clone the repository
```bash
git clone https://github.com/GTheotista/O.R.I.O.N-AI-Assistant.git
cd O.R.I.O.N-AI-Assistant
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

### 3. Install (Interactive Multi-Target or Explicit Flags)
**Windows (PowerShell):**
```powershell
.\setup.ps1 -Scope global -Target claude,antigravity -CleanLegacy -InstallHooks -InstallEnv -InstallApps
```
**macOS / Linux:**
```bash
bash ./setup.sh --scope global --target claude,antigravity --clean-legacy --install-hooks --install-env --install-apps
```

### Common Installer Flags

| Flag (PowerShell / bash) | What it does |
|---|---|
| `-Scope global\|project` / `--scope` | Install into `~/.claude/` (global) or `<TargetDir>/.claude/` (project) |
| `-Target claude\|antigravity\|gemini\|codex\|cursor\|all\|memora` / `--target` | Install for Claude Code, **Antigravity plugin**, **Gemini CLI**, **Codex CLI**, Cursor, all main targets, or print Memora MCP check-only instructions (`memora` is opt-in and never auto-installed) |
| `-CleanLegacy` / `--clean-legacy` | Moves superseded v1 skills & `project-context-analyst.md` into a timestamped backup folder (never permanently deletes) |
| `-InstallHooks` / `--install-hooks` | Safely merges the 3 `PreToolUse` safety hooks into `settings.json` after creating a backup (preserves existing keys) |
| `-InstallContinuityHooks` / `--install-continuity-hooks` | Opt-in (default OFF) installer for `task_continuity.py` hooks (`StopFailure`, `SessionStart`, `PreCompact`, `PostCompact`) |
| `-InstallEnv` / `--install-env` | Creates `.venv` (prefers `uv`), installs pinned `requirements-data-ai.lock.txt`, and registers Jupyter kernel **`data ai`** |
| `-UseFloating` / `--use-floating` | Install from unpinned `requirements-data-ai.txt` instead of the lockfile |
| `-InstallApps` / `--install-apps` | Checks/installs **Tesseract OCR** (`winget` / `brew` / `apt-get`) and probes **Graphify CLI** |
| `-Update` / `-NoUpdate` (`--update` / `--no-update`) | Apply or skip GitHub update check non-interactively |
| `-DryRun` / `--dry-run` | Prints every planned action without touching disk |

---

## Multi-Tool Compatibility (Claude Code & Others)

| Tool | Support | How It Loads ORION |
|---|---|---|
| **Claude Code CLI / IDE** | **Full native** | 28 skills in `.claude/skills/`, 11 agents in `.claude/agents/`, `PreToolUse` hooks in `settings.json`, plus `CLAUDE.md` bootstrap |
| **Antigravity** | **Native plugin** | `-Target antigravity` builds a toggleable plugin (`integrations/antigravity/build_plugin.py`) at `~/.gemini/config/plugins/orion/` (global) or `<project>/.agents/plugins/orion/` (project) with 28 skills, 11 adapted subagents, `rules/AGENTS.md`, and `PreToolUse` `hooks.json` |
| **Gemini CLI** | Skills + `GEMINI.md` | `-Target gemini` copies 28 skills to `~/.gemini/skills/` (or `<project>/.gemini/skills/`) and creates `GEMINI.md` if absent |
| **Codex CLI** | Skills + `AGENTS.md` | `-Target codex` copies 28 skills to `~/.codex/skills/` (or `<project>/.codex/skills/`) and creates `AGENTS.md` if absent |
| **Cursor** | Bootstrap rule | `-Target cursor` writes `.cursor/rules/orion.mdc` pointing to ORION skills, agents, and mandatory routing lock |

> **Keeping `/orion` Active (Never Bare Default Model):**
> 1. Keep `CLAUDE.md` (for Claude Code) or `AGENTS.md` (for other tools) in your repo root so the session reads the **Mandatory Routing Lock**.
> 2. Start sessions with **`/orion <objective>`** (skips menu, goes straight to UUC) or **`/orion`** (opens the interactive Command Center).
> 3. After UUC confirmation, ORION names which `SKILL.md` it loaded and dispatches the matching specialist agent with all 10 canonical task-packet fields — or discloses `Dispatch unavailable — applying <agent> contract inline` if the runtime lacks subagent spawning.

---

## Unified `data ai` Jupyter Kernel & Apps

After running `-InstallEnv` / `--install-env`:
- **Virtual environment:** `.venv/` (171 pinned packages in `requirements-data-ai.lock.txt`).
- **Jupyter / VS Code Notebook kernel:** select **`data ai`** (`data-ai`).
- **Key libraries included:** AI/Agents (`google-adk`, `google-genai`, `langgraph`, `langchain-core`, `openai`, `mcp`, `pydantic`, `python-dotenv`), Data/Stats/ML (`pandas`, `polars`, `numpy`, `pyarrow`, `duckdb`, `scipy`, `statsmodels`, `scikit-learn`, `xgboost`, `lightgbm`), Visualization (`matplotlib`, `seaborn`, `plotly`), Document Intelligence & OCR (`pymupdf`, `pypdf`, `pdfplumber`, `python-docx`, `python-pptx`, `openpyxl`, `pillow`, `pytesseract`), Quality & Security (`pytest`, `pip-audit`, `ruff`, `ipykernel`).

### Optional: Graphify CLI & MCP
ORION drives **Graphify** through its CLI via the `graphify-project-mapping` skill. To optionally register `graphify-mcp` in Claude Code user config:
```bash
claude mcp add --scope user graphify -- "<PATH_TO>/graphify-mcp.exe"
```

---

## Verified Inventory & Roster

### 11 Agents (`agents/` — 10 Specialists + Orchestrator)
| Agent | Tool Boundary | Focus & Playbooks |
|---|---|---|
| `orion-orchestrator` | Full (spawns subagents; no `tools:` allowlist by design) | UUC, gates, routing lock, integration, final delivery |
| `business-analyst` | `Read, Grep, Glob, Bash, Write, Edit` | KPI tree, SQL cohort/funnel/RFM, ROI, exec memos, BRD/PRD/BI, decks (`presentation-drafting`), **+ PDF/DOCX/PPTX/OCR** |
| `data-scientist` | `Read, Grep, Glob, Bash, Write, Edit` | EDA, leakage checks, A/B power/SRM, causal DAG/estimand, uncertainty |
| `ml-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Leakage-safe training, baseline-first, model cards, drift, rollback |
| `ai-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Prompting, RAG/eval, agents, LangGraph, **Google ADK**, MCP Builder, LLM cost efficiency, 400 error triage |
| `data-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | ETL/ELT, warehouse SQL, idempotency, DQ gates, lineage, backfill |
| `platform-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Cloud Run containers, Artifact Registry, Cloud Build, CI/CD, IaC, rollout/rollback, quota/spend |
| `software-engineer` | `Read, Grep, Glob, Bash, Write, Edit` | Application code, APIs, integrations, tooling, TDD |
| `research-analyst` | `Read, Grep, Glob, Bash, WebFetch, WebSearch` | Source-grounded research, comparisons, dated citations |
| `quality-reviewer` | `Read, Grep, Glob, Bash` *(contract read-only)* | Independent diff, acceptance criteria, and security review |
| `git-release-manager` | `Read, Grep, Glob, Bash` *(contract Git-only)* | Preflight, fetch, fast-forward sync, scoped commit, push |

All 11 agents are **model-agnostic** (they inherit whichever model is active in your runtime/session) and enforce the **10-field canonical Task-Packet Gate** (byte-identical across all files), **9-element `Agent report`**, **`Credentials`**, **`Denied commands` (anti-wrapper / fail-fast)**, and **`Untrusted content`** clauses. *Note:* tool-name allowlists are enforced by the runtime; action-level restrictions (e.g., "read-only Bash") are contractual.

### 28 Skills (`skills/`)
- **Master (1):** `orion`
- **Lean Process Skills (14):** `karpathy-engineering-principles`, `plan-and-execute`, `agent-dispatch`, `code-review-cycle`, `git-workflow`, `context-and-token-budget`, `graphify-project-mapping`, `project-document-intelligence`, `test-driven-development`, `systematic-debugging`, `verification-before-completion`, `writing-skills`, `claude-code-auth`, `agent-workflow-diagnostics`
- **Domain, Ops & Security Playbooks (13):** `ai-rag-and-eval`, `ai-agent-and-mcp` *(+ `ai-agent-and-mcp/references/google-adk.md`)*, `llm-request-efficiency`, `claude-api-error-triage`, `ds-eda-and-statistics`, `ml-experiment-lifecycle`, `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `presentation-drafting`, `de-pipeline-and-dq`, `cloud-deploy-and-release`, `architecture-diagrams`, `security-review`

---

## Verification & Honesty Matrix

Run the full **fail-closed** release check from the repo root (also runs in `.github/workflows/ci.yml`):
```bash
python -B skills/orion/scripts/verify-release.py
```
For an **installed copy** (e.g., `~/.claude`) without repo-root `tests/`:
```bash
python -B ~/.claude/skills/orion/scripts/verify-release.py --installed-copy
```

| Check | Status |
|---|---|
| Structural self-check (`orion-selfcheck.py`) | Run via `verify-release.py` (includes `agents.gate_block_uniform`, `agents.no_hardcoded_stale_version`, and `PARTIAL` artifact checks) |
| Repo-root tests (`tests/`) | Guards (E-01/E-03/E-04/E-05/E-06), Antigravity parity, fail-closed release gate (E-02/E-07), `task_checkpoint`, `task_continuity`, `triage_400`, `verify_deck`, SHA-256 manifests |
| `SKILL.md` budget | Checked automatically against 16,384-byte limit (~4,096 est. tokens) |
| Behavioural scenarios (`57` H3 in `behavioral-test-plan.md`) | **12 `VERIFIED` · 18 `PARTIAL` · 0 `FAIL` · 2 `INVALID` · 25 `NOT RUN`** (`eval-logs/A..O.json`, `CT-01..05.json`, `NNL-01..03.json`; Part F4–F12 deferred) |
| Vector / semantic index & persistent memory | **`NOT PROVISIONED`** (design-only in `hybrid-knowledge-engine.md`) |

See [`skills/orion/references/roadmap.md`](skills/orion/references/roadmap.md) and [`skills/orion/references/behavioral-test-plan.md`](skills/orion/references/behavioral-test-plan.md) for full evidence.

---

## Repository Structure

```text
orion-assistant/
├── assets/orion-banner.jpg          # Branding banner
├── agents/                          # 11 agent definitions (10 specialists + orchestrator)
├── docs/add-ons.md                  # Optional add-ons, CLI helpers, and Task Continuity guide
├── eval-logs/                       # Dated behavioural evidence logs (A..O, CT-01..05, NNL-01..03)
├── integrations/antigravity/        # Antigravity plugin builder, rules, and parity guard
├── skills/                          # Master 'orion' + 14 process + 12 domain/ops/security skills
│   └── orion/scripts/
│       ├── orion-selfcheck.py       # Structural & security-clause validator
│       ├── verify-release.py        # Fail-closed release verifier (+ --installed-copy)
│       ├── task_checkpoint.py       # Opt-in Task Continuity checkpoint tool
│       ├── install.ps1 / install.sh # Core skills/agents copier + optional orion.json profile
│       └── hooks/                   # PreToolUse deterministic guard hooks + task_continuity.py
├── tests/                           # Repo-root test suites, vectors, scanner, SHA-256 manifests
├── setup.ps1 / setup.sh             # One-command multi-target setup (Claude/Antigravity/Gemini/Codex/Cursor)
├── CLAUDE.md / AGENTS.md            # Always-on routing lock bootstraps
├── requirements-data-ai.txt         # Human-readable dependency list
├── requirements-data-ai.lock.txt    # 171 pinned packages for reproducible installs
├── CHANGELOG.md / SECURITY.md
└── .github/workflows/ci.yml         # Automated release verification CI
```

## Contributing & Security

- Report security issues or unsafe defaults privately — see [`SECURITY.md`](SECURITY.md).
- For CLI helpers, multi-target installer flags, opt-in Task Continuity hooks, and external add-ons (`memora`, `graphify`), see [`docs/add-ons.md`](docs/add-ons.md).
- Never commit `.env*`, API keys, tokens, personal paths, `.venv/`, `_archive/`, or `graphify-out/`.

## License

Released under the [MIT License](LICENSE) — Copyright (c) 2026 G. Theotista. Optional external companions (such as Memora, AGPL-3.0) are **not** vendored or distributed with this repository.
