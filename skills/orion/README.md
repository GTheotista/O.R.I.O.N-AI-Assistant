# ORION — Operational Reasoning & Intelligence Optimization Network

**Engineering Intelligence Edition** — product release `v2.1.0` ("Process Lean, Domain Deep"). Primary command: `/orion`.

ORION is a prompt-based technical orchestration system for Claude Code: a master skill, a set of routed procedure skills, and a roster of specialist subagents. It has no executable core, no daemon, and no persistent store of its own. Everything it does is composed at runtime from the files in this installation.

---

## Install

**Global (this installation):**

```
~/.claude/skills/orion/          master skill, references, templates, scripts
~/.claude/skills/<skill>/SKILL.md   26 skills routed by the master (14 process + 12 domain/security/ops)
~/.claude/agents/<role>.md       11 specialist subagents
```

**Project-scoped (alternative):**

```
<project>/.claude/skills/orion/
<project>/.claude/skills/<skill>/SKILL.md
<project>/.claude/agents/<role>.md
```

A project-scoped agent with the same `name` as a global one overrides it for that repository, and it may specialize the role but never remove the global role's safety boundary.

Copy the tree as-is. It contains **no credential material of any kind**. It does ship executable files: the deterministic `PreToolUse` guard scripts under `scripts/hooks/` (they read a tool-call payload on stdin and emit a deny decision — they never run on import) and the installers `scripts/install.ps1` / `scripts/install.sh` (they copy files into `~/.claude` and write a timestamped backup).

## Verify the installation

```bash
cd ~/.claude/skills/orion
python scripts/orion-selfcheck.py          # summary; exit 0 = all checks pass
python scripts/orion-selfcheck.py --verbose # one line per check
```

The self-check is **structural**. It validates a defined set of structural invariants — frontmatter, links, counts, workflow parity, reachability, agent contracts, hygiene — and nothing beyond that set. It does not prove that the system as a whole is internally consistent, that every claim in the documentation is true, or that any behaviour is correct. Behavioural evidence comes from the scenarios in `references/behavioral-test-plan.md`, which must be executed in a real Claude Code session.

## Verified inventory

| Item | Count | Verified by |
|---|---|---|
| Global skill directories (including ORION) | 27 | `orion-selfcheck.py` → `inventory.skills` — every directory under `~/.claude/skills/` that contains a `SKILL.md`; the ORION master is included in this figure |
| Non-ORION procedure skills | 26 | `orion-selfcheck.py` → `claims.routing_matrix_covers_all_skills` — the 27 above minus the ORION master (14 process + 12 domain/security/ops) |
| Global agent definitions | 11 | `orion-selfcheck.py` → `inventory.agents` — files under `~/.claude/agents/` |
| Reference files | 31 | `orion-selfcheck.py` → `inventory.references` |
| Delivery templates | 8 | `orion-selfcheck.py` → `inventory.templates` |
| Command Center template files | 4 | `orion-selfcheck.py` → `inventory.command_center` — three category templates plus the `Other` intake guide |

The master skill lists every reference and template by path in its **Reference and template index** section, so nothing has to be discovered by guessing.

## Capability matrix

Three different things are often confused. ORION keeps them apart.

### Available and verified active in this environment

| Capability | Evidence |
|---|---|
| Native interactive Command Center via `AskUserQuestion` | Rendered on `/orion` with no arguments: header `Command`, `multiSelect: false`, three category options, built-in `Other`. |
| The Universal Understanding Checkpoint | Runs before substantive work on every request, including trivial ones. |
| 10 specialist subagent definitions | All 10 files are installed and structurally valid — each declares a `## Contract` block, a task-packet gate, a credential clause and a tool boundary. **Runtime dispatch is evidenced separately:** on 2026-12-20 a fresh session dispatched the nine agents that existed at that date with a read-only probe and every returned exposed tool set matched its declared allowlist exactly (Scenario K); in earlier sessions one dispatch failed with an API quota error and several did not return. Dispatch reliability for every role is therefore evidenced once, not exhaustively — treat per-role dispatch reliability as evidenced but not proven over repeated runs. `business-analyst` (which absorbed `project-context-analyst` in v2.0) is now runtime-verified alongside all other 9 v2.0 agents in Scenario K v2 (2026-12-25, exact 10/10 allowlist match). The definitions were revised on 2026-12-22 (Phase 3 of the upgrade plan — task-packet gate, credential clause, model pins, rewritten role descriptions); the `tools:` allowlists are unchanged, but the current definitions have **not** been re-probed at runtime — that evidence belongs to the behavioural phase. |
| Claude Code CLI | `claude --version` → `2.1.353`. |
| Graphify CLI | `graphify --version` → `0.9.97`, executable at `~/.local/bin/graphify.exe`. |
| Graphify lifecycle policy | Defined once in `references/graphify-lifecycle.md`: six states (`NOT_CHECKED`, `UNAVAILABLE`, `AVAILABLE_NO_GRAPH`, `GRAPH_READY`, `GRAPH_STALE`, `GRAPH_ERROR`), the conditional activation table, the freshness rule, the authorization boundary and the fallback ladder. Owned by the `graphify-project-mapping` skill; the verified CLI contract is in `references/graphify-integration.md`. Structurally validated by `orion-selfcheck.py` → `graphify.*`. |

### Present on disk but **not** active

| Item | Reality |
|---|---|
| `graphify-mcp.exe` | The binary exists, but no `mcpServers` entry is registered in the **Claude Code configuration files that were inspected** — every `mcpServers` map in those files is empty. This statement covers those files only and is not a claim about every MCP configuration on the machine. The MCP server is **not** connected. |
| `graphify status` | Does **not** exist in v0.9.97 — `graphify status` returns `error: unknown command 'status'`. |
| `graphify query` | **Exists** in v0.9.97 (`graphify query --help`): a BFS traversal of `graphify-out/graph.json` for a question. A successful query needs an existing graph, so never report query results or coverage unless a query actually ran. |
| `graphify install --project` | **Listed** by `graphify install --help` in v0.9.97 (`Usage: graphify install [--project] [--strict] [--platform P\|P]`), even though the top-level `graphify --help` documents only `install [--platform P]`. The two help surfaces disagree. Its functional behaviour is **not tested** — verify it in a disposable environment before relying on it. |

### Stated preferences — **not** a runtime inventory

The user's familiar stack (Python, SQL, NumPy, Pandas, Polars, scikit-learn, XGBoost, LightGBM, CatBoost, Statsmodels, SciPy, PyTorch, TensorFlow, OpenAI API, LangChain, LangGraph, Hugging Face, RAG, MCP, LlamaIndex, Docker, Kubernetes, CI/CD, MLOps, PostgreSQL, MySQL, GCP, Snowflake, BigQuery, Databricks, Tableau, Plotly, Matplotlib, Seaborn, Streamlit, Dash, Power BI) is recorded in `references/technical-ecosystem.md`. It records familiarity and preference. It is **not** evidence that a package, account, licence, credential, or service is available. Availability is verified per task, before use.

### Never claim without proof

A knowledge graph, a vector or semantic index, a persistent memory store, a deployment, a Git sync, an MCP integration, or a completed test run. `references/hybrid-knowledge-engine.md`, `references/graphify-lifecycle.md` and `references/graphify-integration.md` define the fallback behaviour when such a layer is absent, and `templates/project-context.md` has an explicit `Not configured` option so a report cannot imply an index that does not exist. A Graphify lifecycle policy is documented; a graph for any given repository is not implied by that policy — it exists only when a build command actually produced it.

## Subagents

| Agent | Tool boundary | Role |
|---|---|---|
| `orion-orchestrator` | Full tool set (no allowlist declared, by design — it must spawn subagents) | Task classification, gates, delegation, integration, final delivery |
| `data-scientist` | Read, Write, Edit, Grep, Glob, Bash | Statistical analysis, causal reasoning, forecasting, evaluation design — not model training or pipeline mechanics |
| `ml-engineer` | Read, Write, Edit, Grep, Glob, Bash | Model lifecycle, reproducibility, serving, drift and rollback — not causal design or LLM systems |
| `ai-engineer` | Read, Write, Edit, Grep, Glob, Bash | LLM, RAG, agents, tool use, evaluation, MCP design — not classical ML training or document extraction |
| `data-engineer` | Read, Write, Edit, Grep, Glob, Bash | Ingestion, orchestration, data quality, lineage, access control — not statistical analysis or application code |
| `software-engineer` | Read, Write, Edit, Grep, Glob, Bash | Application code, APIs, integrations, tooling, tests — not model training or data pipelines |
| `research-analyst` | Read, Grep, Glob, Bash, WebFetch, WebSearch | Source-grounded research, comparison, traceable recommendations — not deliverable review or codebase analysis |
| `quality-reviewer` | Read, Grep, Glob, Bash (read-only use) | Independent review against acceptance criteria |
| `git-release-manager` | Read, Grep, Glob, Bash (Git only) | Preflight, fetch, fast-forward-only sync, scoped commit, push |
| `business-analyst` | Read, Grep, Glob, Bash, Write, Edit | KPI trees, business SQL analytics (cohort/funnel/retention/RFM), ROI/business cases, executive memos, BRD/PRD/BI specs, and project-document intelligence (PDF/DOCX/PPTX/MD → Context Brief & RTM) |

Every agent declares a **Contract** block: inputs, outputs, acceptance criteria, tool boundary, and escalation conditions. The `tools:` allowlist narrows *which* tools a role may call. It cannot by itself constrain *how* Bash is used — the platform has no read-only-Bash primitive — so that part is a contract the agent must honour, and it is stated explicitly in the affected agent files.

**Routing.** Each role's frontmatter `description` states what the role is used for and the artifact it produces; nine of the ten also state which role to use instead where a scope overlaps. A router that cannot tell `data-scientist` from `ml-engineer` from `research-analyst` is guessing; the descriptions are what make that choice decidable. Every role also carries a **task-packet gate**: when any of the ten canonical fields is missing, the role replies `BLOCKED` naming the missing fields instead of improvising.

**Model policy (model-agnostic).** None of the 10 agents or 23 skills pin a specific `model:` in frontmatter — every role inherits whichever model is active in your runtime/session (Claude Code, Antigravity, Cursor, Codex, etc.). For high-stakes orchestration or independent review (`orion-orchestrator`, `quality-reviewer`), select a strong reasoning model in your client; the earlier `model: opus` pins from Phase 3 were removed in v2.0 for portability across providers and quota control.

**Enforcement status:** the `tools:` declarations are structurally validated by `scripts/orion-selfcheck.py`, and **runtime enforcement is now verified**. On 2026-12-20 a fresh session dispatched the nine agents that existed at that date with a read-only probe: every returned exposed tool set matched its declared allowlist exactly, `quality-reviewer` and `git-release-manager` exposed no `Write`/`Edit`, and `orion-orchestrator` retained its full tool set including subagent spawning. `business-analyst` (which absorbed `project-context-analyst` in v2.0) is now runtime-verified alongside all other 9 v2.0 agents in Scenario K v2 (2026-12-25, exact 10/10 allowlist match). See Scenario K in `references/behavioral-test-plan.md`. The agent definitions were subsequently revised on 2026-12-22 (Phase 3 of the upgrade plan: task-packet gate, credential clause, model pins and rewritten role descriptions); the `tools:` allowlists themselves are unchanged, so that probe still describes the tool boundary, but the current definitions have **not** been re-probed at runtime — runtime dispatch evidence belongs to the behavioural phase. The allowlists are an enforced boundary, not only a declared intent — but note that a `tools:` allowlist cannot by itself constrain *how* Bash is used, so that part remains a contract each agent must honour.

## Gates

ORION is permission-aware. A complex task runs, in order: **UUC** (understand) → **Objective-first discovery / Adaptive Grill** (frame) → **Gate A** (shared understanding) → **Gate B** (execution plan approval) → **Explicit Execution Approval** (action-level authorization) → **Execute** → **Verify** → **Deliver**.

The four layers are independent:

| Layer | What it authorizes |
|---|---|
| UUC | Nothing — it confirms comprehension only |
| Gate A | Entry into planning |
| Gate B | Implementation of the approved plan and its scope |
| Explicit Execution Approval | One specific consequential action, at that moment |

No layer implies another. Gate A is not Gate B, and **Gate B never authorizes the consequential actions inside it** — those require their own Explicit Execution Approval. A plan is not authorization. Process skills may shorten their own ceremony for trivial work, but the UUC restate-and-confirm always runs.

The rule and its action classes are owned by one file — `references/execution-protocol.md` §Approval chain. Other files point there instead of restating them.

Change control has a **mandatory artifact**: a Change Request block (`templates/change-request.md`) that must be emitted *before* a material change is applied — change → impact → options → explicit ask, plus approver, timestamp and status. Canonical trigger and exception: `references/execution-protocol.md` §Change control.

The host platform's permission allowlist is a convenience, not a user authorization for the task. `references/permission-security.md` states this and requires explicit authorization even for actions the host would run silently. A standing **user** preference — such as the Git-sync preference — is different: it is the user's explicit authorization given in advance for the actions it names, and it is not re-requested per task.

Status values and severities have one owner: `references/operating-principles.md` §Status vocabulary and §Severity scale (`P0`–`P3`). Other files extend that set; none redefines it. Phase status lives in `references/roadmap.md`.

## Layout

```
SKILL.md                      master skill — the only file always loaded
references/                   31 protocol and policy documents
references/command-center/    the 4 Command Center template files (3 categories + `Other` intake guide)
templates/                    8 delivery artifacts
scripts/orion-selfcheck.py    structural self-validation
README.md                     this file
```

## Provenance

*Provenance: ORION is the current product identity of this installation. Its architecture, skills, agent roles, and Command Center routing are original to this installation. Earlier development snapshots of this installation exist under `~/.claude/backups/` and are not part of the active distribution.*

The Karpathy engineering guidelines and the Superpowers workflow archive were supplied by the user and are integrated as independently triggered, adapted skills. See `references/superpowers-karpathy-integration.md` for the capability map.

## Changing ORION

1. Back up the files you are about to change. Never delete an existing backup.
2. Make surgical changes that trace to a requirement.
3. Run `python scripts/orion-selfcheck.py` — it must exit `0`.
4. For behavioural changes, execute the matching scenario in `references/behavioral-test-plan.md` and update its status. A green self-check is never a substitute.
5. Record what was verified and what was not. `writing-skills` requires version notes, checksums and an updated inventory for a released change.
