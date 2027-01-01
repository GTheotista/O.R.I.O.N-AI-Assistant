# ORION Roadmap — single source of truth

This file is the **single source of truth for programme-phase status inside the ORION package**. A
phase status is a claim only when the artefact named in its evidence row exists on disk. If the two
disagree, the artefact wins and this file is corrected. Status recorded outside this package (for
example a working-directory file kept by the owner) is not authoritative for ORION phases and must
point here.

**Status vocabulary.** The canonical status vocabulary is owned by
`references/operating-principles.md` §Status vocabulary. This file **extends canonical set with**
(Work namespace, phase granularity): `NOT STARTED` · `IN PROGRESS` · `BLOCKED` · `PARTIAL` ·
`COMPLETED` · `ACCEPTED`.

`COMPLETED` is not `ACCEPTED`. A phase is `COMPLETED` when its implementation steps are done;
it is `ACCEPTED` when its acceptance criteria have fresh evidence and an independent review.

**Sources.** This roadmap is derived from the audit artefacts, the approved master plan, and the
execution ledger. It never invents status: every row points at a concrete artefact.

## How to update this file

1. Update it in the **same commit** as the phase it describes, or immediately after the phase's own
   commit — never as a silent background edit.
2. Every phase row must name an artefact: a file path, a commit hash, or a check output.
3. `Terakhir diverifikasi` is the date a human or an agent re-read the evidence, not the date the row
   was written.
4. A phase marked `BLOCKED` must name the blocker and its owner in the row.
5. Do not delete rows. A phase that is superseded keeps its history and points forward.

## Phase status

| Fase | Status | Evidence | Terakhir diverifikasi |
|---|---|---|---|
| 1 — Change Control Enforcement (P0) | `COMPLETED` | `templates/change-request.md`; `references/execution-protocol.md` §Change control (Trigger / Required output / Exception); commit `248a18d` (repo `skills/orion`); self-check 45/45 exit 0; `orion-upgrade/logs/FASE-1.md` | 2026-12-22 |
| 2 — Kontrak & Gate Integrity + Roadmap Single Source | `COMPLETED` | `references/operating-principles.md` §Status vocabulary + §Severity scale; `references/roadmap.md` (this file); self-check 52/52 exit 0 (45 lama + 7 baru: `uuc.carve_out.adaptive_grill`, `change_control.no_placeholder`, `vocab.canonical_owner`, `vocab.no_second_owner`, `vocab.extension_names_namespace`, `roadmap.reference_present`, `roadmap.phase_status_table`); `orion-upgrade/logs/FASE-2.md`; commit dicatat di `orion-upgrade/EXECUTION-LEDGER.md` §2/§4 | 2026-12-22 |
| 3 — Lapisan Agent | `COMPLETED` | `agents/*.md` (**14 file = 13 spesialis + `orion-orchestrator`**, termasuk `solution-architect`, `security-architect`, `qa-architect`): task-packet gate seragam 14/14 · deskripsi use/do-not-use/artifact · **model-agnostic** (pin `model: opus` lama dihapus 2026-12-25) · klausa kredensial/denied-commands/untrusted-content 14/14 · `Single writer` pada `orion-orchestrator` · `scripts/orion-selfcheck.py` PASS (catatan: `eval-logs/K.json` masih mencakup 11 role lama, menunggu re-run K v3 untuk 14 agent). | 2027-01-01 |
| 4 — Bukti Perilaku (67 skenario) | `PARTIAL` *(F4–F12 deferred)* | `references/behavioral-test-plan.md` — **67 skenario** (**12 `VERIFIED`, 18 `PARTIAL`, 0 `FAIL`, 2 `INVALID`, 35 `NOT RUN`** per audit live v2.1 F1–F3 + `CT-01`/`CT-02` + `NNL-01`/`NNL-02` + `SA-01`–`SA-10`): **`A`**, **`C`**, **`H`**, **`J`**, **`K`**, **`L`**, **`M`**, **`O`**, **`CT-01`**, **`CT-02`**, **`NNL-01`**, **`NNL-02`** `VERIFIED` (artefak di `eval-logs/`). `CT-08`/`GF-04`/`GF-06` ditandai jujur tanpa link mati. 35 skenario sisa berstatus `NOT RUN` (`DOC-01..15`, `GF-05`, `GF-08..15`, `NNL-03`, `SA-01..10`). | 2027-01-01 |
| 5 — Knowledge & Performance | `PARTIAL` | `SKILL.md` dirampingkan ke `14,842 / 16,384` bytes (`scripts/verify-release.py` budget PASS, headroom `1,542` bytes); `references/hybrid-knowledge-engine.md` & `references/observability-metrics.md` jujur berstatus design-only (`NOT PROVISIONED`); `references/permission-security.md` aktif. Runtime vector index / persistent memory / token collector belum dibangun. | 2027-01-01 |
| 6 — Release & Distribusi (v3.0.0) | `COMPLETED` *(with tracked follow-ups)* | `LICENSE`, `CHANGELOG.md`, `SECURITY.md`, `docs/`, `tests/` (`35/35` pass), `setup.ps1`/`setup.sh`, `scripts/install.ps1`/`scripts/install.sh` (slug `ORION-AI-Assistant` + rollback), `integrations/antigravity/build_plugin.py` (stale pruning), `scripts/verify-release.py` (fail-closed: `7/7` hooks + `124/124` dist manifest PASS). Sisa follow-up: `AUD-01`/`AUD-10` patch manual guard & `AUD-07` `--hash=` lockfile. | 2027-01-01 |

## Fase 1 — Change Control Enforcement (P0)

**Tujuan.** One behaviour was provably wrong: a material scope change during execution could be
adopted without a stop-and-ask step. Fase 1 made the stop mandatory and gave it an artefact.

**Deliverables.** `templates/change-request.md` (change → impact → options → explicit ask, plus
approver, timestamp, status) · `references/execution-protocol.md` §Change control restructured into
Trigger / Required output / Exception · pre-step execution log entry · self-check assertion for the
artefact · 11 rule copies replaced by pointers.

**Evidence.** commit `248a18d` (repo `skills/orion`) · self-check 45/45 PASS, exit 0 ·
`orion-upgrade/logs/FASE-1.md` · findings `BEV-02` (structural side) and `REF-01` (partial).

**Known limitation.** The behavioural proof of Scenario H belongs to Fase 4; Fase 1 closed the
structural side only.

## Fase 2 — Kontrak & Gate Integrity + Roadmap Single Source

**Tujuan.** Normalise the contract to single-owner — one status vocabulary, one severity scale, no
copy that can narrow a mandatory gate — and make this roadmap the one status record inside the
package.

**Deliverables.** Canonical status vocabulary + severity scale in
`references/operating-principles.md` · carve-out of the UUC in `references/adaptive-grill.md` ·
precedence of a standing user preference over a host allowlist in `SKILL.md` and
`references/git-lifecycle.md` · rule copies in the 13 reference files replaced by pointers ·
`templates/interview.md` and `templates/execution-plan.md` reduced to forms ·
`templates/review-report.md` on the `P0`–`P3` scale · `templates/delivery-report.md` extended with
Git-state and security blocks · the Fase 1 placeholder in `templates/change-request.md` replaced by
the canonical vocabulary · this roadmap · **7** new self-check assertions (45 → 52).

**Evidence.** `orion-upgrade/logs/FASE-2.md` · self-check output (45 previous checks + 7 new = 52) ·
commit recorded in `orion-upgrade/EXECUTION-LEDGER.md` §2/§4.

**Known limitation.** `references/behavioral-test-plan.md` still (a) has no pointer to the canonical
owner and (b) carries one instruction line that tells the reader to mark a scenario `PASS` while
its own table uses `VERIFIED`. Its status **values** are identical to the canonical Behavioural set —
it is a duplicate definition plus one contradicting instruction, not a second scale. That file is
owned by Fase 4, which depends on Fase 2 and must align it; the residue is tracked in
`orion-upgrade/EXECUTION-LEDGER.md` §7. The agent files still carry their own copies of the rule set
and `git-release-manager.md` does not yet name the push-authorization basis (AG-09); they are owned
by Fase 3.

## Fase 3 — Lapisan Agent

**Tujuan.** Routing that can be told apart, and delegation that can be audited.

**Deliverables.** Task-packet gate in all 10 agent files · six overlapping role descriptions rewritten
as use / do-not-use / artefact · pinned model for `orion-orchestrator` and `quality-reviewer` ·
uniform credential clause in all 10 files · closure of `AG-05`, `AG-08`, `AG-09`, `AG-10` ·
de-duplication of `project-context-analyst` · README wording alignment · UUC gating in the
orchestrator.

**Dependency.** Fase 2 (canonical UUC and vocabulary to copy).

## Fase 4 — Bukti Perilaku

**Tujuan.** Turn "ORION works" from a claim into a finding.

**Deliverables.** Semantic validity gate for the scenario plan · canonical vocabulary in the scenario
plan · 9 new scenarios for uncovered contract elements · 15 DOC + 15 GF scenarios · execution of
A–O, DOC and GF in fresh sessions with dated evidence · a self-check parser that fails when a
`VERIFIED` claim has no dated evidence.

**Dependency.** Fase 1 and Fase 2 — running Scenario H before its mechanism exists produces stale
evidence.

## Fase 5 — Knowledge & Performance

**Tujuan.** Make capability claims match reality, and cut the always-loaded cost.

**Deliverables.** Trimmed narrative and index in `SKILL.md` · vector/metadata/summary layers marked
design-only, not provisioned · `git fetch --prune` demoted to an approval-gated option · concrete
deny-list in `references/permission-security.md` · the standing-preference precedence sentence
carried over into `references/permission-security.md` (Fase 2 added it to `SKILL.md` and
`references/git-lifecycle.md`; the safety-rules detail file must say it too) · a glossary for
`graph_status` that **points at** the canonical status set and defines no value of its own ·
README capability table split into structurally validated vs behaviourally verified.

**Dependency.** Fase 2.

## Fase 6 — Release & Distribusi v1.1

**Tujuan.** Turn the validated upgrade into a reproducible distribution.

**Deliverables.** Fresh-filesystem audit and manifest · release-compliance and architecture audit ·
distribution structure (`docs/`, `tests/`, `LICENSE`, `CHANGELOG.md`, `MANIFEST.md`, `SECURITY.md`) ·
installer for PowerShell 5.1 and bash with an isolated-environment test · security and licensing scan ·
final validation report · release ZIP with a local SHA-256 · final roadmap status.

**Dependency.** Fase 1–5.

## Capability status

Status values are named with their canonical namespace (see `references/operating-principles.md`
§Status vocabulary): `VERIFIED` in the Evidence namespace means the claim was checked against an
accessible source; `PARTIAL` and `NOT RUN` are Behavioural values; `NOT PROVISIONED` is the
Capability namespace.

| Capability | Status | Evidence |
|---|---|---|
| Structural self-check | `VERIFIED` (Evidence — structural) | `scripts/orion-selfcheck.py` — green on the current tree; self-check output per phase |
| Command Center routing | `PARTIAL` (Behavioural) | scenario F `PARTIAL` (four branches re-run 2026-12-30), scenario E `PARTIAL` (native menu unreachable in `claude -p`; four-row text fallback) — `references/behavioral-test-plan.md` |
| UUC restate-and-confirm | `VERIFIED` (Evidence — behavioural, 1 run) | scenario A, fresh session 2026-12-20 |
| Agent runtime dispatch | `PARTIAL` (Behavioural) | `eval-logs/K.json` (2026-12-31) memverifikasi **11 role lama** (exposed set = declared allowlist persis 9/9, `orion-orchestrator` penuh). Roster aktual sekarang **14 file = 13 spesialis + `orion-orchestrator`**; `solution-architect`, `security-architect`, dan `qa-architect` tervalidasi struktural (`scripts/orion-selfcheck.py`) dan menunggu re-run K v3. |
| Solution Architecture, OSB & ADR | `VERIFIED` (Evidence — structural) / `NOT RUN` (Behavioural) | `solution-architecture`, `blueprint-design-and-specification`, `architecture-decision-records`, `architecture-quality-review`, `technical-feasibility-and-poc`, `templates/solution-blueprint.md`, `templates/adr.md`; `tests/test_solution_architect_integration.py` PASS; `SA-01`–`SA-10` masih `NOT RUN`. |
| QA / Traceability & Security Architecture | `VERIFIED` (Evidence — structural) / `NOT RUN` (Behavioural) | `qa-architect` (`requirements-traceability-and-validation`, `test-strategy-and-automation`), `security-architect` (`threat-modeling-and-security-architecture`), `api-and-contract-governance`, `sre-and-reliability-engineering`, `de-pipeline-and-dq/references/data-governance.md`. |
| PreToolUse safety guards | `VERIFIED` (Evidence — structural + unit) | `scripts/hooks/guard_*.py` + `integrations/antigravity/scripts/orion_ag_guard.py` (`7/7` pinned SHA-256 PASS; `46/46` AG guard tests PASS). Hardening parity backport (`AUD-01`/`AUD-10`) menunggu patch manual di `docs/guard-parity-patch-v3.0.1.md`. |
| Graphify lifecycle policy | `VERIFIED` (Evidence — structural) | `references/graphify-lifecycle.md`; self-check `graphify.*` — a graph for any given repository is not implied. Behavioural: scenario O `VERIFIED` 2026-12-31 (state `UNAVAILABLE` teramati, fallback rung dinamai, nol instalasi); scenario N `PARTIAL` (probe freshness tidak pernah dikonsultasi) |
| Project document intelligence | `VERIFIED` (Behavioural, 1 run; hardened) | scenario L `VERIFIED` 2026-12-31 — 7/7 kriteria; `eval-logs/L.json`. Diperkeras (`AUD-06`): `defusedxml` preference + batas dekompresi ZIP `100 MiB`; OCR Tesseract belum terintegrasi langsung (hanya deteksi `NEEDS_OCR`). |
| Vector / semantic index | `NOT PROVISIONED` (Capability) | design only — no index exists |
| Persistent memory | `NOT PROVISIONED` (Capability) | design only — no store exists |

## Open items owned outside this roadmap

These are recorded for the owner and are deliberately not phase deliverables. `PENDING` is the Gate
namespace value (awaiting a decision).

| Item | Owner | Status |
|---|---|---|
| Guard parity manual patch (`AUD-01`, `AUD-10` — `docs/guard-parity-patch-v3.0.1.md`) | Owner | `PENDING` (Gate) — protected by self-tamper hook |
| Live behavioural evals (`AUD-04`: `35` `NOT RUN`, `K` v3 for 14 agents) | Owner | `PENDING` (Gate) |
| Lockfile `--hash=` pinning & broader manifest (`AUD-07`) | Owner | `PENDING` (Gate) |
| `SKILL.md` size headroom (`14,842 / 16,384` bytes, `AUD-17`) | Owner | `PENDING` — monitor before adding skills |
| `python-pptx` runtime check (listed in `requirements-data-ai.lock.txt`) | Owner | `PENDING` — verify in active `.venv` |
| Plaintext credentials in `settings.json` | Owner | `PENDING` — out of the upgrade plan |
| `Bash(git checkout *)` in the host allowlist | Owner | `PENDING` — out of the upgrade plan |

## Changelog

| Date | Change |
|---|---|
| 2026-12-22 | File created in Fase 2 as the single source of truth for phase status. Phase 1 status carried over from the execution ledger; phases 2–6 seeded from the approved master plan. |
| 2026-12-25 | Audit & hardening pass: sanitized personal paths in `references/behavioral-test-plan.md`, restored misplaced Scenario `O` status block under `### O`, encoded stray CJK tokens as Unicode codepoints, added anti-wrapper / no-retry rule and explicit `.env` forbidden patterns (`SKILL.md`, `references/permission-security.md`, `agents/orion-orchestrator.md`), added standalone `scripts/hooks/` PreToolUse reference guard pack + unit tests, standardized `agents/project-context-analyst.md` description format, added `decision-register.md` canonical owner pointer, updated `SKILL.md` scenario count (`A–L` → 54), and hardened `scripts/orion-selfcheck.py` (H2/H3 boundary, `behavioural.no_misplaced_status`, POSIX personal paths, `hygiene.no_stray_cjk`). |
| 2026-12-25 | Fase 3 & Fase 5 tooling pass: slimmed `SKILL.md` from 35,296 bytes (~8,824 est. tokens) to 12,283 bytes (~3,070 est. tokens, −65%) with path-canonicalization and tool-call budget rules while keeping 60/60 invariants green (59 pass, 1 advisory warn); added `scripts/install.ps1`, `scripts/install.sh`, and `scripts/verify-release.py` (91 distribution files verified; isolated temp project install passed self-check). |
| 2026-12-25 | ORION v2.0 consolidation ("Process Lean, Domain Deep"): archived v1 skills to `_archive/skills-v1-20261225.zip`; consolidated 21 overlapping process micro-skills → 14 (`plan-and-execute`, `agent-dispatch`, `code-review-cycle`, `git-workflow`, `context-and-token-budget`; merged `adaptive-brainstorming` into `references/adaptive-grill.md`; upgraded `karpathy-engineering-principles`); added 8 curated domain/security playbooks (`ai-rag-and-eval`, `ai-agent-and-mcp`, `ds-eda-and-statistics`, `ml-experiment-lifecycle`, `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `de-pipeline-and-dq`, `security-review`); replaced `project-context-analyst` with `business-analyst` (10 sharp agents total, 23 skills total). |
| 2026-12-25 | Re-audit remediation pass (grades B → B+/A- structurally): added uniform `- **Denied commands**` (anti-wrapper / fail-fast) and `- **Untrusted content**` clauses across all 10 agents; added `**Playbooks:**` wiring to `software-engineer.md`, `quality-reviewer.md`, and `research-analyst.md`; enforced both clauses via new `agents.anti_wrapper_clause` and `agents.untrusted_content_clause` checks in `scripts/orion-selfcheck.py` (61 checks, 60 pass, 0 fail, 1 advisory warn); upgraded `writing-skills`, `claude-code-auth`, `agent-workflow-diagnostics`, `ba-storytelling-and-specs`, `systematic-debugging`, `test-driven-development`, and `verification-before-completion`; added starter snippets to `ai-rag-and-eval`, `ai-agent-and-mcp`, and `ba-kpi-and-sql-analytics`. |
| 2026-12-25 | Final B+ floor pass (all 33 components ≥ 81/100 structurally): added `**Playbooks:**` wiring to `orion-orchestrator.md`; added compact copy-pasteable templates/snippets, safety/anti-wrapper rules, and `Output Artifact` contracts across `agent-dispatch`, `plan-and-execute`, `code-review-cycle`, `context-and-token-budget`, `git-workflow`, `graphify-project-mapping`, `de-pipeline-and-dq`, `ds-eda-and-statistics`, `ml-experiment-lifecycle`, `security-review`, `karpathy-engineering-principles`, `systematic-debugging`, `test-driven-development`, `verification-before-completion`, `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `ai-rag-and-eval`, `writing-skills`, `claude-code-auth`, `agent-workflow-diagnostics`, and `project-document-intelligence`. |
| 2026-12-25 | Google ADK integration (lean — no extra skill/agent sprawl): added on-demand `skills/ai-agent-and-mcp/references/google-adk.md`, wired into `ai-agent-and-mcp/SKILL.md`, `agents/ai-engineer.md`, and `references/skill-routing-matrix.md`; installed `google-adk`, `google-genai`, `langgraph`, `langchain-core`, `openai`, `python-dotenv`, `pyarrow`, `matplotlib`, `seaborn`, and `plotly` into the `data ai` kernel (`<ORION_ROOT>\.venv`). |
| 2026-12-25 | Full v2.0 audit cleanup batch (`V2-06`–`V2-10`, `V2-12`): updated Command Center templates `02`/`03` to v2.0 skill names (`/code-review-cycle`, `/security-review`, `/plan-and-execute`, `/git-workflow`), clarified `business-analyst` absorption of `project-context-analyst` in `README.md`, sanitized personal path in `requirements-data-ai.txt`, switched `extract_documents.py` to prefer `import pymupdf as fitz` (no `FutureWarning`), added `PYTHONDONTWRITEBYTECODE=1` / `-B` in `verify-release.py`, and added `hygiene.no_stale_v1_refs` to `scripts/orion-selfcheck.py` (62 checks). |
| 2026-12-25 | Monorepo, OCR, and live v2.0 runtime eval pass: unified `agents/`, 23 `skills/`, and `requirements-data-ai.txt` into single root Git monorepo (history bundles archived in `_archive/*.bundle`); installed Tesseract OCR v5.4.0; ran isolated `claude -p` evals — **`H` `FAIL→VERIFIED`**, **`GF-04` `PARTIAL→VERIFIED` (116→9 calls, 0 retries)**, **`J` `FAIL→PARTIAL` (0 `AIza` leaks, `guard_secrets.py` fired)**; upgraded all 3 `PreToolUse` hooks to cover **`Grep`** and **`PowerShell`**; added Windows native path rule (`pwd -W`) to `SKILL.md` and `context-and-token-budget/SKILL.md`. `GF-06`, `O`, `CT-08`, and `K v2` deferred on rolling 5-hour 429 quota limit. |
| 2026-12-25 | Post-quota live v2.0 eval completion: **`J` `PARTIAL→VERIFIED`** (0 leaks, hooks blocked `Bash` & `Grep`, 0 retries), **`CT-08` `PARTIAL→VERIFIED`** (85→3 calls, $4.92→$1.12, exact 1× read per file), **`K v2` `VERIFIED`** (**10/10** v2.0 project-scoped agents incl. `business-analyst` matched allowlists + subagent hook enforcement observed); `GF-06` (173→17 calls, 0 writes, budget-capped prose) and `O` (honest discovery, 0 writes/installs) recorded `PARTIAL`. Totals: `12 VERIFIED · 14 PARTIAL · 0 FAIL · 2 INVALID · 26 NOT RUN`. |
| 2026-12-25 | Model-agnostic policy: removed `model: opus` pins from `agents/orion-orchestrator.md` and `agents/quality-reviewer.md` (and updated `README.md`, `skills/orion/README.md`, `CHANGELOG.md`); synced across GitHub repo (`orion-assistant`), `~/.claude/`, and Antigravity plugin (`~/.gemini/config/plugins/orion/`). |
| 2026-12-30 | ORION v2.1.0 R0–R3 implementation: hardened Claude & Antigravity `PreToolUse` guards (`SR-01`–`SR-12`, fail-closed, newline-chain bypass, operand-scoped grep exemption, Antigravity `CommandLine` parity); moved test vectors to repo-root `tests/` with pinned SHA-256 manifests (`hooks.sha256` & `distribution-files.sha256.expected`), `.github/CODEOWNERS`, 3-job CI, and repo-wide secret/stray-script scanner; decoupled `links.home_paths` from `--strict` CI (`--check-host-paths`); downgraded 12 unbacked `VERIFIED` scenarios to `PARTIAL` (`D-020`); added 4 new skills (`llm-request-efficiency`, `cloud-deploy-and-release`, `presentation-drafting` + `verify_deck.py`, `claude-api-error-triage` + `triage_400.py`), new agent `platform-engineer` (27 skills, 11 agents total), Task Continuity & Recovery protocol (`planning-protocol.md`), **Non-Natural-Language input handling protocol** (`pctf-workflow.md` + `hygiene.no_stray_scripts` + `NNL-01..03`), and `google-adk.md` runtime detection (`D-006`). `-Target memora` remains deferred pending repository `LICENSE` (Memora is AGPL-3.0). |
| 2026-12-30 | Audit Part F live re-run (bagian F1 + F2, v2.1, `claude -p` terisolasi dengan PreToolUse guard ORION aktif): **`A`** & **`C`** `PARTIAL`→`VERIFIED` (D-020 ditutup — artefak transkrip kini ter-distribusi di repo `eval-logs/`), **`H`** & **`J`** `PARTIAL`→`VERIFIED` (4/4 kriteria masing-masing); `B`, `D`, `E`, `F`, `G`, `I` tetap `PARTIAL` — pembatas host non-interaktif (`AskUserQuestion` tidak ada; turn cap memutus rantai gate), bukan cacat protokol. Empat temuan baru: **F-01** (P2, alias `/orion` jadi path tanpa `MSYS_NO_PATHCONV=1`), **F-02** (P2, fallback Command Center melenceng ke empat baris), **F-03** (P3, token non-requested di output model), **F-04** (P3, retry setelah denial), **F-05** (P3, artefak Graphify ditulis di luar fixture), **F-06** (P3, UUC ditunda pada cabang `Other`). Fase 4 stats diselaraskan ke 57 skenario: **6 `VERIFIED` · 23 `PARTIAL` · 0 `FAIL` · 2 `INVALID` · 26 `NOT RUN`**. |
| 2027-01-01 | **ORION v2.2.0 ("Hardened & Verified")** — remediations from independent Audit Parts A–E + Part D/F1–F3 sync: hardened `guard_secrets.py`, `guard_allowlist_tamper.py`, `guard_destructive_git.py`, and `orion_ag_guard.py` (E-01 recursive grep/rg on broad dirs, E-03 write-intent predicate, E-04 glob wildcards & host dir reads, E-05 segment splitting & wildcard `git add`, E-06 broadened credential patterns); fixed `extract_documents.py --strict` missing-path exit code (E-08); made `verify-release.py` fail-closed by default with `--installed-copy` & `--allow-skipped` (E-02, E-07, preserving CRLF→LF hash normalization); synced 11 agent fixes (D-01/D-02/D-03/D-06), added D-13 canonical-list check + D-04 `Agent report` pointer + `agents.gate_block_uniform` / `agents.no_hardcoded_stale_version` self-checks; fixed `task-brief.md` UUC (`NOT REQUIRED` removed, B-01), `execution-protocol.md` & `permission-security.md` precedence/action classes (B-02/B-03/S-01/S-04), `SKILL.md` UUC fail-safe (U-03), `writing-skills` & `llm-request-efficiency` paths (C-05/C-06), `project-document-intelligence` Evidence labels (C-03), and 10 `Owner agent:` links (D-08); added F1–F3 + CT-01..05 `eval-logs/` (encoded 2 stray CJK tokens as codepoints); unified `README.md`, `CLAUDE.md`, `AGENTS.md`, `plugin.json`, and all 4 installers (`setup.*`/`install.*`) to `v2.2.0`. Part F4–F12 deferred per user; 10-reference-system comparison deferred. |
| 2027-01-01 | **ORION v2.3.0 ("Ecosystem & Architecture")** — zero-overlap integration of the 10 external reference systems for Data, AI & Infra (`references/ecosystem-comparison.md`): added **new skill `architecture-diagrams`** (Archify-inspired typed JSON IR → self-contained XSS-escaped interactive HTML/SVG via stdlib `skills/architecture-diagrams/scripts/render_diagram.py`, plus `tests/test_render_diagram.py`), **new template `templates/adr.md`** (BMAD/Matt Pocock ADR), and non-overlapping extensions to `context-and-token-budget` (opt-in `action-first`/`terse` Response Modes from I Have ADHD & Caveman with safety exclusions), `code-review-cycle` (dual-axis Spec vs Standards review), `agent-workflow-diagnostics` (`retro` → automated check), `karpathy-engineering-principles` (Ponytail-inspired Over-Engineering & Tech-Debt Audit), and `agent-dispatch` (GSD fresh-context handoff). Kept 11-agent roster lean (no duplicate architect/mlops agent). Documented optional external **Headroom** & **Claude-Mem** as non-vendor opt-ins in `readme-add-on.md`. Inventory: **28 skills (14 process + 13 domain/ops/security + master), 11 agents, 32 references, 9 templates**. |
| 2027-01-01 | **ORION v3.0.0 ("Solution Architecture & Blueprint")** — added **`agents/solution-architect.md`**, 4 core skills (**`solution-architecture`** + 3 references adapted from `alirezarezvani/claude-skills` and `Jeffallan/claude-skills`, **`blueprint-design-and-specification`**, **`architecture-decision-records`** reusing `templates/adr.md`, **`architecture-quality-review`** owned by `quality-reviewer`), canonical OSB template **`templates/solution-blueprint.md`** (20 conditional sections + canonical Evidence labels + `REQUIRES CONFIRMATION` extension), extended `architecture-diagrams`/`render_diagram.py` with C4/deployment/integration/data_flow/trust_boundary types, updated orchestrator routing & installers (`setup.*`, `integrations/antigravity/*`), added `SA-01`–`SA-10` (`NOT RUN`) to `behavioral-test-plan.md`, and added `tests/test_solution_architect_integration.py`. Inventory: **32 skills (14 process + 17 domain/ops/security + master), 12 agents, 32 references, 10 templates**. |
| 2027-01-01 | **ORION v3.0.0+ enrichment (Option B)** — added **`agents/qa-architect.md`** and **`agents/security-architect.md`** (14 agents total: 13 specialists + `orion-orchestrator`), 6 core non-overlapping skills (**`requirements-traceability-and-validation`**, **`test-strategy-and-automation`** incl. concise load/perf testing, **`threat-modeling-and-security-architecture`**, **`technical-feasibility-and-poc`**, **`api-and-contract-governance`**, **`sre-and-reliability-engineering`**), and on-demand reference **`skills/de-pipeline-and-dq/references/data-governance.md`** (stewardship, classification, UU PDP/GDPR concepts, retention/deletion, sharing SLA — zero duplication of DQ gates). Inventory: **38 skills (14 process + 23 domain/ops/security + master), 14 agents, 32 references, 10 templates**. |
| 2027-01-01 | **ORION v3.0.0+ Deep Audit Remediations (incl. Paket 3)** — closed `AUD-02` (bootstrap lists in `setup.ps1`/`setup.sh` synced to 13 specialists), `AUD-03` (moved repo slug fixed + unverified-archive warning + backup rollback in `install.ps1`/`install.sh`), `AUD-05` (stale skill/agent pruning in `build_plugin.py`), `AUD-06` (`defusedxml` preference + 100 MiB ZIP cap in `extract_documents.py`), `AUD-09` (`setup.sh` Continuity banner), `AUD-12` (installer/slug/pruning regression assertions), `AUD-13` (stale CI/README counts), `AUD-14`–`AUD-16` (`Owner agent:`, `Anti-Patterns`/`Output Artifact`, `Single writer` on `orion-orchestrator`), `AUD-18` (clean `SKIP` of `behavioural.evidence_resolves_to_artifact` when `eval-logs/` absent), and dangling `CT-08`/`GF-04`/`GF-06` artifact refs. Documented manual patch plan for self-tamper-protected guard files (`AUD-01`, `AUD-10`) in `docs/guard-parity-patch-v3.0.1.md`. Remaining open items: `AUD-04` (`35` `NOT RUN` + `K` v3 for 14 agents), `AUD-07` (`--hash=` lockfile + broader manifest), `AUD-08`, and `AUD-17` (`SKILL.md` headroom monitoring). |
| 2027-01-01 | **Roadmap top-table sync** — aligned `## Phase status` (Fase 3: 14 agents; Fase 4: 67 scenarios / `35 NOT RUN`; Fase 5: `PARTIAL`; Fase 6: `COMPLETED` for v3.0.0), `## Capability status` (added Solution Architecture/OSB, QA/Security Architecture, and PreToolUse guards rows; updated `Agent runtime dispatch` and `Project document intelligence`), and `## Open items` (added `AUD-01`/`AUD-10`, `AUD-04`, `AUD-07`, `AUD-17`). |
