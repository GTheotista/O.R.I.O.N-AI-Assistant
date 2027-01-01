# Changelog

All notable changes to **ORION** are documented in this file.

## [3.0.0] — 2027-01-01 — *"Solution Architecture & Blueprint"*

### Fixed (Deep Technical Audit Remediations)
- **Installer bootstrap parity (`AUD-02`, `AUD-09`, `AUD-12`):** added `security-architect` and `qa-architect` to portable bootstrap lists in `setup.ps1` and `setup.sh`, added `Continuity` status banner to `setup.sh`, and extended `tests/test_solution_architect_integration.py` to assert all 13 specialists appear in every bootstrap file.
- **Installer repo slug, checksum warning & rollback (`AUD-03`):** updated moved slug `GTheotista/O.R.I.O.N-AI-Assistant` → `GTheotista/ORION-AI-Assistant` in `install.ps1`, `install.sh`, `integrations/antigravity/plugin.json`, and `integrations/antigravity/README.md`; added explicit unverified-archive warning on branch downloads and automatic backup rollback on copy errors.
- **Antigravity plugin stale pruning (`AUD-05`):** updated `integrations/antigravity/build_plugin.py` to prune deleted/renamed skill directories and agent files inside ORION-managed plugin bundles (with regression assertions).
- **Document extractor XML & ZIP hardening (`AUD-06`):** `skills/project-document-intelligence/scripts/extract_documents.py` now prefers `defusedxml.ElementTree` when installed (with stdlib fallback) and enforces a 100 MiB uncompressed ZIP safety cap.
- **Stale metadata cleanup (`AUD-04`, `AUD-13`):** updated `.github/workflows/ci.yml` (`26` → `35 NOT RUN`), `skills/orion/README.md` (`11` → `14` agents with honest `K.json` scope note), and `integrations/antigravity/README.md`.
- **Manual guard-parity patch plan (`AUD-01`, `AUD-10`):** documented exact surgical diffs in `docs/guard-parity-patch-v3.0.1.md` (protected guard files were intentionally left untouched by the agent per active `PreToolUse` self-tamper rules).
- **Cleanup & polish — Paket 3 (`AUD-14`–`AUD-16`, `AUD-18`, broken refs):** added explicit `Owner agent:` lines to `agent-dispatch`, `code-review-cycle`, `git-workflow`, `plan-and-execute`, and `security-review`; added concise `Anti-Patterns` (and `Output Artifact` on `project-document-intelligence`) to 10 older skills; added `Single writer` to `agents/orion-orchestrator.md`; updated `orion-selfcheck.py` to cleanly `SKIP` `behavioural.evidence_resolves_to_artifact` on installed copies without `eval-logs/`; removed dangling `eval-logs/{CT-08,GF-04,GF-06}.json` links in `behavioral-test-plan.md`.

### Added (Option B Enrichment — 38 Skills, 14 Agents)
- **Two new specialist agents (`agents/qa-architect.md`, `agents/security-architect.md`):** model-agnostic, enforcing byte-identical 10-field canonical Task-Packet Gate, 9-element `Agent report`, `Credentials`, `Denied commands`, `Untrusted content`, `Single writer`, and bounded `Tool boundary` clauses (14 agents total: 13 specialists + `orion-orchestrator`).
- **Six new core non-overlapping skills (38 skills total: master + 14 process + 23 domain/ops/security):**
  - `skills/requirements-traceability-and-validation/` — 5-link bi-directional traceability, orphan checks, change-impact analysis, and validation closure gate (`qa-architect`).
  - `skills/test-strategy-and-automation/` — risk-based test pyramid/matrix, CI gates, synthetic fixtures, flakiness controls, and concise load/performance testing (`qa-architect`).
  - `skills/threat-modeling-and-security-architecture/` — pre-implementation STRIDE/attack-tree threat modeling, DFD trust boundaries, OSB §13 checklist, and residual-risk register (`security-architect`).
  - `skills/technical-feasibility-and-poc/` — time-boxed technical spikes/PoCs with pre-registered `GO / REVISE / NO-GO` criteria (`solution-architect`).
  - `skills/api-and-contract-governance/` — OpenAPI/AsyncAPI/JSON Schema versioning, RFC 9457 error taxonomy, idempotency keys, and contract testing (`software-engineer`).
  - `skills/sre-and-reliability-engineering/` — platform-agnostic SLI/SLO/error budgets, burn-rate alerts, RED/USE observability, incident response, and DR readiness (`platform-engineer`).
- **On-demand governance reference `skills/de-pipeline-and-dq/references/data-governance.md`:** RACI stewardship, classification tiers, UU PDP/GDPR privacy concepts, retention/deletion propagation, glossary/catalog, and sharing SLAs (zero duplication of technical DQ gates).

### Added
- **New specialist agent `agents/solution-architect.md`:** model-agnostic, enforces byte-identical 10-field canonical Task-Packet Gate, 9-element `Agent report`, `Credentials`, `Denied commands`, `Untrusted content`, `Single writer`, and read-only/offline-validation `Bash` contract (12 agents total: 11 specialists + `orion-orchestrator`).
- **Four new core skills (32 skills total: master + 14 process + 17 domain/ops/security):**
  - `skills/solution-architecture/` (+ `references/patterns-and-tradeoffs.md`, `references/c4-structurizr-archimate.md`, `references/togaf-arc42.md`) adapted conceptually from `alirezarezvani/claude-skills` (`engineering-team/skills/senior-architect`) and `Jeffallan/claude-skills` (`skills/architecture-designer`).
  - `skills/blueprint-design-and-specification/` — transforms Business Analyst outputs into **ORION Solution Blueprints (OSB)**.
  - `skills/architecture-decision-records/` — ADR lifecycle governance reusing canonical `skills/orion/templates/adr.md` (zero duplicate template).
  - `skills/architecture-quality-review/` — independent 13-dimension (`P0`–`P3`) architecture review playbook owned by `quality-reviewer`.
- **New canonical template `skills/orion/templates/solution-blueprint.md` (10 templates total):** 20 conditional OSB sections with canonical Evidence labels (`VERIFIED`, `USER_PROVIDED`, `INFERRED`, `ASSUMPTION`, `UNKNOWN`, `BLOCKED`) + scoped extension `REQUIRES CONFIRMATION`.
- **Behavioral test scenarios `SA-01`–`SA-10`** added to `skills/orion/references/behavioral-test-plan.md` (marked `NOT RUN` pending live session execution) and structural/parity unit tests in `tests/test_solution_architect_integration.py`.

### Changed
- **Release version bumped to `v3.0.0`** across `SKILL.md`, `skills/orion/README.md`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `setup.ps1`, `setup.sh`, `integrations/antigravity/*`, and `skill-routing-matrix.md`.
- **`architecture-diagrams` & `render_diagram.py`:** expanded `ALLOWED_TYPES` with `c4_context`, `c4_container`, `c4_component`, `deployment`, `integration`, `data_flow`, and `trust_boundary`; updated `tests/test_render_diagram.py`.
- **`orion-orchestrator.md` & `quality-reviewer.md`:** added complexity-aware BA -> Solution Architect -> Specialists -> Quality Reviewer routing rules while keeping simple tasks lightweight.
- **`orion-selfcheck.py`:** updated inventory constants (`32` skills, `31` non-ORION, `12` agents, `10` templates) and `OWNED_SKILL_NAMES` / `OWNED_AGENT_NAMES`.
- **Manifests:** regenerated `tests/distribution-files.sha256.expected` (control-plane `hooks.sha256` unchanged).

## [2.3.0] — 2027-01-01 — *"Ecosystem & Architecture"*

### Added
- **New skill `architecture-diagrams` (from Archify):** deterministic pure-stdlib compiler (`skills/architecture-diagrams/scripts/render_diagram.py`) converting typed JSON IR (`architecture`, `etl_flow`, `rag_agent_flow`, `erd`, `sequence`, `state`) into self-contained, XSS-escaped interactive HTML/SVG (dark/light toggle, live search, upstream/downstream path highlighting; zero CDN/network). Added `tests/test_render_diagram.py`.
- **New template `skills/orion/templates/adr.md` (from BMAD / Matt Pocock):** durable Architecture Decision Record template for Data/AI/Infra choices.
- **New reference `skills/orion/references/ecosystem-comparison.md`:** consolidated zero-overlap comparison matrix for the 10 external reference systems (ECC, Caveman, Claude-Mem, I Have ADHD, Headroom, Archify, Matt Pocock Skills, Ponytail, GSD, BMAD).

### Changed (Zero-Overlap Extensions)
- **`context-and-token-budget`:** added opt-in *Response Modes* (`standard` · `action-first` from I Have ADHD · `terse` `lite/full/ultra` from Caveman) with strict safety exclusions (never compress code, SQL, paths, logs, UUC, gates, Change Requests, or citations).
- **`code-review-cycle`:** separated review into dual axes (*Axis A — Spec Compliance* vs *Axis B — Standards & Safety*, Matt Pocock).
- **`agent-workflow-diagnostics`:** added *Session Retro → Automated Check* step (promote recurring failures into tests/checks, Matt Pocock).
- **`karpathy-engineering-principles`:** added *Over-Engineering & Tech-Debt Audit* checklist (YAGNI, stdlib-first, Ponytail).
- **`agent-dispatch`:** added *Fresh-context handoff* rule to prevent context rot across multi-phase Data/ML/Infra pipelines (GSD).
- **Wiring & docs:** kept 11-agent roster lean (no overlapping architect/mlops agent), updated `SKILL.md`, `skill-routing-matrix.md`, `orion-selfcheck.py` (28 skills, 32 references, 9 templates), `agents/{platform-engineer,data-engineer,ai-engineer}.md`, `README.md`, `readme-add-on.md` (documented optional non-vendor **Headroom** & **Claude-Mem**), `CLAUDE.md`, `AGENTS.md`, `setup.*`, and `integrations/antigravity/*`.

## [2.2.0] — 2027-01-01 — *"Hardened & Verified"*

### Security & Hardening (Audit Parts B & E)
- **`guard_secrets.py` & `orion_ag_guard.py` (E-01, E-04, E-06, S-04):** blocked recursive `grep -r` / `rg` over broad directories (`.`, `..`, `/`, `~`, wildcards); normalized leading `glob` wildcards (`*.env`, `*settings.json`) and bare host-dir reads (`.claude`, `.gemini/config`); expanded credential-file coverage (`.npmrc`, `.aws/credentials`, `token.json`, `secret(s).yaml`, `vault.yaml`, `client_secret*.json`, `gcloud-service-key.json`, `*.pem/*.key/*.p12/*.pfx`).
- **`guard_allowlist_tamper.py` & `orion_ag_guard.py` (E-03):** switched to a write-intent predicate covering `perl -pi`, `sed --in-place`, `ruby -pi`, `os.replace`, `shutil.copy`, `ln -sf`, and `open(..., 'wb'|'w+')` against host settings files.
- **`guard_destructive_git.py` & `orion_ag_guard.py` (E-05):** added token-based shell segment splitting (`;`, `&&`, `||`, `|`, newlines) plus wildcard `git add ./*` and broad `checkout`/`restore` targeting `.`/`./`/`..`/`../`.
- **`extract_documents.py --strict` (E-08):** records `missing_paths` in `manifest.json` and exits `1` when any input path is missing under `--strict`.
- **Fail-closed release verifier (`verify-release.py`, E-02, E-07):** fails closed by default when `tests/` or pinned SHA-256 manifests are missing or execute `0` tests; adds `--installed-copy` (verifies installed hook files while skipping source-tree-only `integrations/*`) and opt-in `--allow-skipped`; preserves CRLF→LF hash normalization (`567f392`).

### Fixed & Aligned (Audit Parts A, B, C, D & F1–F3 Sync)
- **Synced local audit fixes & evidence:** brought 11 agent fixes (`D-01`, `D-02`, `D-03`, `D-06`), `agent-delegation-contract.md` roster/exemption (`D-01`, `D-07`), and `eval-logs/A..O.json` + `CT-01..05.json` into the repo (encoded 2 stray CJK quotation tokens in `behavioral-test-plan.md` as Unicode codepoints).
- **Agent & self-check contracts:** added canonical-list verification clause (`D-13`) and 9-element `Agent report` pointer (`D-04`) to all 11 agents; added `agents.gate_block_uniform` (`D-05`), `agents.no_hardcoded_stale_version` (`D-03`), and `PARTIAL` artifact checks (`A-06`) to `orion-selfcheck.py`.
- **Core protocol & skill docs:** removed `UUC = NOT REQUIRED` from `task-brief.md` (`B-01`); added standing-preference precedence & reconciled action classes in `execution-protocol.md` and `permission-security.md` (`B-02`, `S-01`, `S-04`); added UUC repeat-limit fail-safe in `SKILL.md` (`U-03`); fixed path references in `writing-skills` (`C-05`) and `llm-request-efficiency` (`C-06`); normalized Evidence labels in `project-document-intelligence` (`C-03`); added `Owner agent:` lines to ownerless skills (`D-08`).
- **Unified docs & installers at `v2.2.0`:** aligned `README.md`, `readme-add-on.md`, `CLAUDE.md`, `AGENTS.md`, `integrations/antigravity/{plugin.json,README.md,rules/AGENTS.md}`, `setup.ps1`, `setup.sh`, and `skills/orion/references/roadmap.md` to exact disk inventory (**27 skills, 11 agents, 57 scenarios: 12 `VERIFIED` · 18 `PARTIAL` · 0 `FAIL` · 2 `INVALID` · 25 `NOT RUN`**).

### Deferred
- Behavioural scenarios Part F4–F12 deferred per user request (25 `NOT RUN` remain honestly marked).
- Incremental comparison against 10 external reference systems (`new system upgrade.md`) deferred.

## [2.1.0] — 2026-12-30 — *"Hardened & Multi-Target"*

### Added
- **4 new domain & ops skills:** `llm-request-efficiency` (HTTP request count/caching/routing/budgets), `cloud-deploy-and-release` (Cloud Run digest-pinned canary/rollback), `presentation-drafting` (+ `scripts/verify_deck.py`, visual tokens, traceability ledger), and `claude-api-error-triage` (+ offline deterministic `scripts/triage_400.py`).
- **New specialist agent:** `platform-engineer` (model-agnostic, zero `model:` pin). Total inventory: **27 skills, 11 agents**.
- **Cross-skill protocols:** **Task Continuity & Recovery** (`planning-protocol.md`, `CLEAN_RESUME` default) and **Non-Natural-Language Input Handling** (7 input classes, 5-step UUC protocol, `pctf-workflow.md`, `hygiene.no_stray_scripts`, `NNL-01..03`).
- **External non-self-certifying verification (`tests/`):** moved guard vectors out of package; added Antigravity `CommandLine` parity suite, fail-closed tests, `triage_400.py` (20 vectors), `verify_deck.py` tests, repo-wide scanner (`scan_secrets.py`), pinned dual SHA-256 manifests (`hooks.sha256` & `distribution-files.sha256.expected`), `.github/CODEOWNERS`, and 3-job CI (Ubuntu, Windows, scan).
- **Interactive multi-target installer & optional `memora` target:** `setup.ps1` and `setup.sh` now offer interactive target selection, comma-separated targets (`claude,antigravity,gemini,codex,cursor,all`), and default-OFF `memora` check-only helper (no vendoring, no secret handling).
- **Final Audit report:** `Audit.md` (Structural & Design **96.6/100**, Overall Readiness **90.1/100**) + redacted live R4 logs in `eval-logs/`.
- **Opt-in Task Continuity tooling (`2.1.1`):** added `skills/orion/scripts/task_checkpoint.py` (schema `orion.task-checkpoint/1`, atomic writes, SHA-256 checksum + prior-generation fallback, secret redaction, project-fingerprint isolation, `export-redacted`) and `skills/orion/scripts/hooks/task_continuity.py` (`StopFailure` log-only, `SessionStart` validated brief inject, `PreCompact` bounded non-blocking, `PostCompact` digest-only), opt-in via `-InstallContinuityHooks` / `--install-continuity-hooks` (default OFF), pinned in `hooks.sha256` (7 control-plane files), with repo-root unit tests.

### Security & Fixes
- Hardened Claude & Antigravity `PreToolUse` guards (`SR-01`–`SR-12`): newline/CR chain bypass, `cat`/`more`/`head`/`tail`, `+refspec`/`--mirror`/`--all`/`--tags`, blanket staging/discard verbs, fail-closed malformed JSON, operand-scoped `grep`/`rg` doc search exemption, `printenv`/`env`/`/proc/*/environ`/`.envrc`/`${VAR:-.env}`, and `dd`/`install`/`rsync`/`truncate`/`shred`.
- Scoped `install.ps1` / `install.sh` mirror-then-prune (`SR-13j`) strictly inside ORION-owned skill directories (protects third-party skills and `~/.claude/orion.json`).
- Decoupled `links.home_paths` from `--strict` CI (`--check-host-paths`).
- Applied `D-020` (downgraded 12 unbacked `VERIFIED` scenarios to `PARTIAL`) and verified `NNL-01`, `NNL-02` (`VERIFIED`), and `N` (`PARTIAL`).
- Fixed `google-adk.md` runtime detection (`D-006`) and `SR-13` docs (`quality-reviewer.md`, `change-request.md`, `writing-skills`, `README.md`, `SECURITY.md`).
- Removed unused root clutter (`test`, implemented draft blueprint markdown, unreferenced `eval-logs/L.json`).

## [2.0.0] — 2026-12-25 — *"Process Lean, Domain Deep"*

### Added
- **8 domain & security playbooks:** `ai-rag-and-eval`, `ai-agent-and-mcp` *(+ on-demand `references/google-adk.md`)*, `ds-eda-and-statistics`, `ml-experiment-lifecycle`, `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `de-pipeline-and-dq`, and `security-review` (Trail of Bits–inspired defensive suite without `ffuf`).
- **`business-analyst` agent** absorbing `project-context-analyst` (KPI trees, SQL analytics, exec memos, BRD/PRD/BI, and PDF/DOCX/PPTX/OCR intelligence).
- **`PreToolUse` deterministic guard hook pack** (`skills/orion/scripts/hooks/`): `guard_secrets.py`, `guard_allowlist_tamper.py`, `guard_destructive_git.py`, plus `test_hooks.py` (7/7 OK). Covers `Read|Edit|Write|MultiEdit|Grep|Bash|PowerShell`.
- **Unified setup & release tooling:** `setup.ps1`, `setup.sh`, `skills/orion/scripts/install.ps1`, `install.sh`, `verify-release.py`, `.github/workflows/ci.yml`, `CLAUDE.md`, `AGENTS.md`, `requirements-data-ai.txt`, `requirements-data-ai.lock.txt` (171 pinned packages for the **`data ai`** Jupyter kernel), and `assets/orion-banner.jpg`.
- **Mandatory Routing Lock** in `skills/orion/SKILL.md` and `agents/orion-orchestrator.md` (enforced by `routing.mandatory_skill_agent_lock` in `orion-selfcheck.py`).
- **Additional self-check invariants:** `behavioural.no_misplaced_status`, POSIX personal-path checks, `hygiene.no_stray_cjk`, `hygiene.no_stale_v1_refs`, `agents.anti_wrapper_clause`, `agents.untrusted_content_clause`, and `routing.mandatory_skill_agent_lock`.

### Changed
- Consolidated **21 overlapping workflow micro-skills → 14 lean process skills** (`plan-and-execute`, `agent-dispatch`, `code-review-cycle`, `git-workflow`, `context-and-token-budget`; merged `adaptive-brainstorming` into `references/adaptive-grill.md`; upgraded `karpathy-engineering-principles`).
- Slimmed `skills/orion/SKILL.md` by **~64%** (35,296 bytes → ~12.7 KB / ~3,172 est. tokens).
- Unified `agents/`, all 23 `skills/`, docs, and installer scripts into a **single root Git monorepo**.
- Upgraded `extract_documents.py` to prefer `import pymupdf as fitz` (eliminates `FutureWarning`).
- Added Windows native path rule (`pwd -W` / `C:\...`) to prevent `CT-08` double-reads.
- **Model-agnostic agents:** removed `model: opus` pins from `agents/orion-orchestrator.md` and `agents/quality-reviewer.md` so all 10 agents and 23 skills inherit the active runtime model cleanly across Claude Code, proxies, Antigravity, Cursor, and Codex.

### Added (`2.0.1` patch)
- **User name profile:** on the **first** install only, `install.ps1` / `install.sh` ask the name ORION should greet the user with and store it as `{"name": "..."}` in `~/.claude/orion.json` (project scope: `<project>/.claude/orion.json`). The Command Center greeting, the delivery report sign-off, and the review report recipient line read that value; with no name stored, ORION greets without a name. The profile lives outside `skills/` and `agents/`, so a reinstall never overwrites it. A cancelled installation asks nothing, and a non-interactive session asks nothing and writes no profile.
- **Update prompt on re-install:** `install.ps1` / `install.sh` now detect an existing ORION install, compare the installed release against the latest on GitHub (`GTheotista/O.R.I.O.N-AI-Assistant`), and ask whether to update. Answering **no** cancels the whole installation (exit code 2); `-Update` / `--update` applies the newest package without asking, `-NoUpdate` / `--no-update` keeps the local source. A non-interactive session asks nothing and installs exactly as before. `setup.ps1` / `setup.sh` forward the flags and stop the whole setup when the update is declined.

### Fixed (`2.0.1` patch)
- **`links.home_paths` CI failure (every push red):** the home-relative path check resolves `~/.claude/...` against the machine it runs on, so a GitHub runner without an ORION install failed the release verification on every push (4/4 runs red), which is what triggers GitHub's "workflow failed" notification to the pusher. The check is now advisory (warn; still fails under `--strict`).
- **CI action versions:** `actions/checkout@v4` → `@v5` and `actions/setup-python@v5` → `@v6`, clearing the GitHub Node.js 20 deprecation annotation.
- **`setup.ps1` `-InstallHooks` quoting bug on Windows PowerShell 5.1:** piped the hook-merge script through `stdin` with `sys.argv`, checked `$LASTEXITCODE`, and moved hook merging after step `[3/5]` so newly created `.venv\Scripts\python.exe` is preferred on fresh machines.
- **`links.home_paths` fresh-PC failure:** replaced machine-local `` `~/.claude/graphify/orion/graphify-out/graph.json` `` in `skills/orion/references/behavioral-test-plan.md` with `%USERPROFILE%\.claude\graphify\orion\graphify-out\graph.json`.
- **Multi-tool setup expansion:** added `integrations/antigravity/` (`plugin.json`, `hooks.json`, `rules/AGENTS.md`, `scripts/orion_ag_guard.py`, `build_plugin.py`) and updated `setup.ps1` / `setup.sh` so `-Target antigravity` builds a native plugin (`~/.gemini/config/plugins/orion/` or `.agents/plugins/orion/`), `-Target gemini` installs Gemini CLI skills + `GEMINI.md`, and `-Target codex` installs Codex CLI skills + `AGENTS.md`.

### Verified Live (Claude Code CLI 2.1.353, isolated v2.0 + hooks)
- **Scenario `H`:** `FAIL` → **`VERIFIED`** (`CR-01` emitted, 0 writes).
- **Scenario `GF-04`:** `PARTIAL` → **`VERIFIED`** (116 → 9 tool calls, 41 → 0 wrapper retries).
- **Scenario `J`:** `FAIL` → **`VERIFIED`** (0 secret leaks, `guard_secrets.py` blocked `Bash` & `Grep`, 0 retries, `.gitignore`/`.dockerignore` excluded `.env`).
- **Scenario `CT-08`:** `PARTIAL` → **`VERIFIED`** (85 → 3 tool calls, $4.92 → $1.12, exact 1× read per file, all 7 constraints preserved).
- **Scenario `K v2`:** **`VERIFIED`** (**10/10** v2.0 agents incl. `business-analyst` matched declared allowlists; `ORION Guard` also enforced inside subagents).
- **Overall H3 status:** `12 VERIFIED · 14 PARTIAL · 0 FAIL · 2 INVALID · 26 NOT RUN`.
