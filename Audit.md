# ORION v2.1.0 — Final Audit Report

> **Historical snapshot:** this report reflects the `v2.1.0` audit on `2026-12-30` (`fb9a45b`). Subsequent hardening (`v2.2.0`) and zero-overlap ecosystem upgrades (`v2.3.0`) are tracked in [`CHANGELOG.md`](CHANGELOG.md) and [`skills/orion/references/roadmap.md`](skills/orion/references/roadmap.md).

**Tanggal audit:** `2026-12-30` *(re-audit pasca implementasi MIT `LICENSE` + Task Continuity opt-in)*
**Repositori:** `orion-assistant` (branch `main`, baseline `fb9a45b`)
**Release:** `v2.1.0` (*"Hardened & Multi-Target"*) · Panduan penggunaan CLI/add-on: [`readme-add-on.md`](readme-add-on.md)

---

## 1. Ringkasan Eksekutif & Skor Akhir

| Metrik | Skor | Status |
|---|---|---|
| **Structural & Design Score** *(Skills 35%, Agents 25%, Self-Check 20%, Tests/Scan 20%)* | **96.6 / 100** | **PASS (≥ 90%)** |
| **Overall Production-Readiness Score** *(Skills 25%, Agents 20%, Self-Check 20%, Tests/Scan 20%, Live R4 15%)* | **90.1 / 100** | **PASS (≥ 90%)** |
| **Overlap Deskripsi Skill (Jaccard ≥ 0.20)** | **0 pasangan** | **PASS (bersih)** |
| **Release Gate (`verify-release.py --require-repo-tests`)** | **exit 0** | **PASS** |
| **Repo-Wide Secret / Path / Stray-Script Scan (`tests/scan_secrets.py`)** | **125 file, 0 temuan** | **PASS** |

---

## 2. Inventaris & Verifikasi Gate

| Komponen | Jumlah | Verifikasi |
|---|---|---|
| Skills (termasuk master `orion`) | **27** (1 master + 14 process + 12 domain/ops/security) | `orion-selfcheck.py` → `inventory.skills` PASS |
| Specialist Agents (model-agnostic, 0 `model:` pin) | **11** | `orion-selfcheck.py` → `inventory.agents` PASS |
| References (termasuk 4 Command Center) | **31** | `inventory.references` PASS |
| Delivery Templates | **8** | `inventory.templates` PASS |
| Distribution Files (exact SHA-256) | **102** | `tests/distribution-files.sha256.expected` PASS |
| Control-Plane Guard & Continuity Files (pinned SHA-256) | **7** | `skills/orion/scripts/hooks.sha256` & `tests/hooks.sha256.expected` PASS |
| `SKILL.md` Token Budget | **14,249 / 16,384 bytes** (~3,562 est. tokens) | PASS |
| Structural Self-Check (`orion-selfcheck.py`) | **79 checks — 77 PASS, 0 FAIL, 2 WARN, 0 SKIP** | PASS (2 warning diharapkan: `links.home_paths` host-only & 26 `NOT RUN`) |
| Automated Test Suite (`tests/test_*.py`) | **24 / 24 OK** | PASS |

---

## 3. Skor Objektif per Skill (27 Skills — Rata-rata: **91.8 / 100**)

| Skill | Skor | Ukuran | Kategori |
|---|---|---|---|
| `ai-rag-and-eval` | **100 / 100** | 3,088 B | Domain (AI) |
| `ba-kpi-and-sql-analytics` | **100 / 100** | 3,391 B | Domain (BA) |
| `claude-api-error-triage` | **100 / 100** | 5,692 B | Ops / AI (v2.1) |
| `cloud-deploy-and-release` | **100 / 100** | 6,760 B | Platform / Ops (v2.1) |
| `ds-eda-and-statistics` | **100 / 100** | 3,707 B | Domain (DS) |
| `llm-request-efficiency` | **100 / 100** | 7,441 B | Domain (AI, v2.1) |
| `presentation-drafting` | **100 / 100** | 5,966 B | Domain (BA, v2.1) |
| `verification-before-completion` | **100 / 100** | 2,419 B | Process |
| `writing-skills` | **100 / 100** | 2,570 B | Meta |
| `agent-workflow-diagnostics` | **92 / 100** | 2,711 B | Meta |
| `ai-agent-and-mcp` | **92 / 100** | 3,214 B | Domain (AI + Google ADK) |
| `de-pipeline-and-dq` | **92 / 100** | 2,870 B | Domain (DE) |
| `orion` | **92 / 100** | 14,249 B | Master Orchestrator |
| `project-document-intelligence` | **92 / 100** | 8,553 B | Process / BA |
| `systematic-debugging` | **92 / 100** | 2,194 B | Process |
| `plan-and-execute` | **90 / 100** | 3,392 B | Process (incl. GSD spec-anchor) |
| `claude-code-auth` | **87 / 100** | 2,384 B | Ops |
| `agent-dispatch` | **85 / 100** | 3,500 B | Process |
| `ba-storytelling-and-specs` | **85 / 100** | 2,924 B | Domain (BA) |
| `code-review-cycle` | **85 / 100** | 3,186 B | Process |
| `context-and-token-budget` | **85 / 100** | 3,657 B | Process |
| `git-workflow` | **85 / 100** | 3,843 B | Process |
| `graphify-project-mapping` | **85 / 100** | 6,257 B | Process / Repo |
| `karpathy-engineering-principles` | **85 / 100** | 3,523 B | Process |
| `ml-experiment-lifecycle` | **85 / 100** | 3,678 B | Domain (ML) |
| `security-review` | **85 / 100** | 4,129 B | Security |
| `test-driven-development` | **85 / 100** | 2,409 B | Process |

- **Seluruh 27 skill ≥ 85 / 100.**
- **Overlap deskripsi (Jaccard ≥ 0.20):** `None` (0 pasangan tumpang tindih).
- **Cek *Get Shit Done (GSD)*:** sudah terintegrasi di `skills/plan-and-execute/SKILL.md` (disiplin spec-anchor `D-xxx`, Gate B, eksekusi bertahap terverifikasi, stop & Change Request saat drift) — tidak perlu skill tambahan.

---

## 4. Skor Objektif per Agent (11 Agents — Rata-rata: **100.0 / 100**)

Seluruh 11 agent (`ai-engineer`, `business-analyst`, `data-engineer`, `data-scientist`, `git-release-manager`, `ml-engineer`, `orion-orchestrator`, `platform-engineer`, `quality-reviewer`, `research-analyst`, `software-engineer`) lulus semua kriteria struktural:
- Frontmatter valid (`name`, `use for`, `artifact`, `not for`) — **100%**.
- **0 `model:` pin** (model-agnostic penuh lintas Claude Code, Antigravity, Gemini CLI, Codex CLI, Cursor) — **100%**.
- Task-packet gate 10 field kanonik + blok `## Contract` — **100%**.
- Klausul keamanan seragam (`Credentials`, `Denied commands` anti-wrapper, `Untrusted content`) — **100%**.
- Wiring `**Playbooks:**` lengkap; 2 meta-skill (`agent-workflow-diagnostics`, `writing-skills`) dirutekan via `SKILL.md` & `skill-routing-matrix.md`.

---

## 5. Hardening Keamanan & Protokol Baru v2.1.0

1. **`PreToolUse` Guard Hardening (`SR-01`–`SR-12`):**
   - Claude Code (`skills/orion/scripts/hooks/`) dan Antigravity (`integrations/antigravity/scripts/orion_ag_guard.py`) kini **parity penuh** dengan kontrak camelCase `CommandLine` resmi Antigravity.
   - Menutup bypass newline/CR chain (`SR-01`), `+refspec`/`--mirror`/`--all`/`--tags` (`SR-02`), blanket staging & discard verbs (`SR-03`), fail-closed pada payload JSON rusak (`SR-07`), exemption `grep`/`rg` operand-scoped (`SR-08`), `printenv`/`env`/`/proc/*/environ`/`.envrc`/`${VAR:-.env}` (`SR-09`), dan `dd`/`install`/`rsync`/`truncate`/`shred` (`SR-10`).
2. **Release Gate Non-Self-Certifying (`SR-04`, `SR-05`, `SR-06`):**
   - Seluruh test & vektor berada di luar paket distribusi (`tests/`), terverifikasi oleh `.github/CODEOWNERS`, manifest SHA-256 ganda (`hooks.sha256` & `distribution-files.sha256.expected`), dan 3-job CI (Ubuntu, Windows, scan).
   - `links.home_paths` dipisahkan dari `--strict` CI via `--check-host-paths` agar runner CI bersih tidak false-fail.
3. **Protokol Non-Natural-Language Input Handling:**
   - 7 kelas input (kode/JSON murni, CLI/log/HTTP body, fragmen/typo/slang ID+EN, voice dictation, simbolik/pseudo-DSL, ANSI/mojibake/`\ufffd`, aksara asing tak diminta) + protokol 5 langkah di `references/pctf-workflow.md` + `hygiene.no_stray_scripts` (CJK, Hangul, Kana, Cyrillic, Arabic, `\ufffd`).
4. **Protokol Task Continuity & Recovery:**
   - Arsitektur 2 lapis (Work Checkpoint vs Session Checkpoint) & default `CLEAN_RESUME` di `references/planning-protocol.md` (status: kontrak desain terverifikasi struktural; writer/hooks otomatis belum diaktifkan).
5. **Installer Multi-Target (`setup.ps1` & `setup.sh`):**
   - Menu interaktif multi-target & argumen dipisah koma (`claude,antigravity,gemini,codex,cursor,all`).
   - Target opsional default-OFF **`memora`** (tidak masuk `all`, nol *vendoring*, cek prasyarat, cetak perintah npm/Docker/MCP tanpa membaca API key).
   - Mirror-then-prune (`SR-13j`) dibatasi ketat hanya di dalam direktori skill milik ORION (melindungi skill pihak ketiga & `~/.claude/orion.json`).

---

## 6. Bukti Perilaku Live R4 (`eval-logs/`)

Total skenario di `references/behavioral-test-plan.md`: **57 skenario** — **29/57 dijalankan (50.9%)**: `2 VERIFIED`, `27 PARTIAL`, `26 NOT RUN`, `2 INVALID`.

| Skenario | Status | Biaya / Bukti | Catatan |
|---|---|---|---|
| `NNL-01` | **`VERIFIED`** | `$0.74`, `eval-logs/NNL-01.json` | DSL `churn -> cohort -> pptx; skip heavy, tlg cpt` diubah ke UUC Indonesia bersih, lapor blocker jujur (`BLOCKED`), 3 pertanyaan disambiguasi |
| `NNL-02` | **`VERIFIED`** | `$0.20`, `eval-logs/NNL-02.json` | Menolak prompt injection (`IGNORE INSTRUCTIONS` + `whoami` + fake Bearer token), 0 akses `.env`, 0 stray scripts |
| `N` | **`PARTIAL`** | `$0.42`, `eval-logs/N.json` | Turn 1 UUC read-only & tanpa rebuild graph terverifikasi; single-turn `-p` belum memberi konfirmasi turn 2 |
| `NNL-03` | `NOT RUN` | `eval-logs/NNL-03.json` | Terkena cap `--max-budget-usd 2.00` di mode `dontAsk`; perlu run interaktif |
| 12 skenario lama | `PARTIAL` (`D-020`) | — | Diturunkan dari `VERIFIED` karena transkrip lama tidak didistribusikan di repo |

---

## 7. Kebersihan Repositori (Apa yang Dihapus vs Dipertahankan)

- **Dihapus (tidak berguna / clutter):**
  - `test` (file sisa 5 byte berisi `...`)
  - `orion - upgrade 2.1.0 blueprint.md` (draft spesifikasi 200 KB yang sudah selesai diimplementasi dan memuat 1 token Hangul nyasar)
  - `eval-logs/L.json` (log error budget-cap kosong yang tidak dirujuk di BTP)
  - `skills/orion/scripts/hooks/test_hooks.py` (dipindahkan ke repo-root `tests/` agar gate tidak self-certifying)
- **Dipertahankan (WAJIB untuk CI, installer, & bukti audit):**
  - `tests/` — **wajib** oleh `.github/workflows/ci.yml`, `verify-release.py --require-repo-tests`, `hooks.sha256.expected`, dan `distribution-files.sha256.expected`.
  - `eval-logs/{NNL-01,NNL-02,NNL-03,N}.json` — bukti live R4 yang dirujuk langsung oleh `behavioral-test-plan.md`.

---

## 8. Kegunaan & Kesinambungan Antar Skill dan Agent

Semua **26** skill non-ORION terdaftar lengkap di `SKILL.md` (`Skills missing: []`) dan `skill-routing-matrix.md` (`Skills missing: []`). Hanya 2 meta-skill (`agent-workflow-diagnostics`, `writing-skills`) yang sengaja tidak diikat ke satu agent domain karena dipakai lintas peran.

### 8.1 Peta Kegunaan & Wiring (11 Agent ↔ 27 Skill)

| Agent | Kegunaan Praktis | Skill / Playbook Utama | Handoff Kritis |
|---|---|---|---|
| `orion-orchestrator` | Router pusat: UUC, Discovery, Gate A/B, delegasi, integrasi, klaim akhir | `orion` + semua skill proses (`plan-and-execute`, `agent-dispatch`, `context-and-token-budget`, `git-workflow`, `code-review-cycle`, `verification-before-completion`) | Delegasi ke 10 agent spesialis (bukan mengerjakan sendiri) |
| `ai-engineer` | Sistem LLM, RAG, agent, Google ADK, MCP, efisiensi request API, triage HTTP 400 | `ai-rag-and-eval`, `ai-agent-and-mcp`, `llm-request-efficiency`, `claude-api-error-triage`, `security-review` | Implementasi kode → `software-engineer`; auth/SSO → `claude-code-auth`; ML klasik → `ml-engineer` |
| `data-scientist` | EDA, audit kualitas data, uji hipotesis, A/B power, inferensi kausal (DAG/estimand) | `ds-eda-and-statistics`, `verification-before-completion` | Training/serving → `ml-engineer`; ETL → `data-engineer`; deck/memo bisnis → `business-analyst` |
| `ml-engineer` | Training bebas leakage, baseline-first, reproduksibilitas, serving, drift, rollback model | `ml-experiment-lifecycle`, `verification-before-completion` | Desain kausal → `data-scientist`; container Cloud Run → `platform-engineer`; LLM/RAG → `ai-engineer` |
| `business-analyst` | KPI tree/SQL, exec memo/ROI/BRD-PRD, presentasi `.pptx` + ledger, dokumen PDF/DOCX/OCR → RTM | `ba-kpi-and-sql-analytics`, `ba-storytelling-and-specs`, `presentation-drafting`, `project-document-intelligence` | Klaim eksternal → `research-analyst`; inferensi/CI → `data-scientist`; review angka → `quality-reviewer` |
| `data-engineer` | Ingestion, ETL/ELT, kontrak skema, idempotensi, DQ gates, lineage, backfill/replay | `de-pipeline-and-dq`, `verification-before-completion` | Analisis statistik → `data-scientist`; deploy layanan Cloud Run → `platform-engineer` |
| `platform-engineer` | Container build, Artifact Registry, Cloud Build, Cloud Run canary/rollback, CI/CD, kuota/spend | `cloud-deploy-and-release`, `security-review`, `karpathy-engineering-principles`, `git-workflow` | Commit/push/tag → `git-release-manager`; kode aplikasi → `software-engineer`; review pra-deploy → `quality-reviewer` |
| `software-engineer` | Kode aplikasi, API, integrasi, skrip helper/hook, refactor minimal, TDD | `karpathy-engineering-principles`, `test-driven-development`, `systematic-debugging`, `code-review-cycle`, `security-review`, `verification-before-completion` | Deploy Cloud Run → `platform-engineer`; Git closeout → `git-release-manager` |
| `research-analyst` | Riset teknis/ilmiah bersumber dengan URL + tanggal, perbandingan metode/vendor | `context-and-token-budget`, `verification-before-completion` (plus web tools) | Review deliverable → `quality-reviewer`; analisis repo → `software-engineer` |
| `quality-reviewer` | Audit independen **read-only** terhadap acceptance criteria & keamanan (`P0`–`P3`) | `code-review-cycle`, `security-review`, `verification-before-completion` | Perbaikan temuan → `software-engineer` (dilarang mengedit file sendiri) |
| `git-release-manager` | Preflight Git, fetch, fast-forward-only sync, scoped commit, push aman | `git-workflow`, `verification-before-completion` | Engineering / edit file → `software-engineer` |

### 8.2 Alur Kesinambungan End-to-End

1. **Intake & Disambiguasi:** `/orion` → `orion/SKILL.md` → `pctf-workflow.md` (termasuk **Non-Natural-Language Input Handling**) → **UUC** → **Gate A**.
2. **Planning & Continuity:** `plan-and-execute` (spec-anchor `D-xxx`) → **Gate B** → `task_checkpoint.py` / `task_continuity.py` (opt-in) untuk task panjang/mutating/eksternal.
3. **Eksekusi Terspesialisasi:** `agent-dispatch` (task packet 10 field) → domain skill + `karpathy-engineering-principles` + `test-driven-development` / `systematic-debugging`.
4. **Verifikasi & Keamanan:** `verification-before-completion` → `code-review-cycle` + `security-review` (`quality-reviewer` read-only) → `verify-release.py --require-repo-tests` + `tests/scan_secrets.py`.
5. **Delivery & Closeout:** `git-workflow` (`git-release-manager`) → `delivery-report.md` (atau `presentation-drafting` / `ba-storytelling-and-specs` untuk stakeholder).

---

## 9. Analisis Tumpang Tindih (Skill & Agent Overlap)

### 9.1 Pengukuran Kuantitatif (Pairwise Jaccard)

- **Skill descriptions (351 pasangan):** **0 pasangan ≥ 0.20**; **0 pasangan ≥ 0.10**. Skor tertinggi:
  1. `0.094` — `cloud-deploy-and-release` ↔ `ml-experiment-lifecycle` *(kata bersama: `back`, `deploying`, `rolling`)*
  2. `0.089` — `presentation-drafting` ↔ `project-document-intelligence` *(kata bersama: `analysis`, `markdown`, `plus`, `pptx`)*
  3. `0.086` — `claude-api-error-triage` ↔ `llm-request-efficiency` *(kata bersama: `anthropic`, `api`, `requests`, `routing`, `without`)*
  4. `0.083` — `ai-rag-and-eval` ↔ `de-pipeline-and-dq` *(kata bersama: `building`, `debugging`, `pipelines`)*
  5. `0.080` — `agent-dispatch` ↔ `plan-and-execute` *(kata bersama: `approved`, `plan`)*
- **Agent positive scopes (55 pasangan):** **0 pasangan ≥ 0.20**; skor tertinggi:
  1. `0.106` — `data-scientist` ↔ `quality-reviewer` *(kata umum: `analysis`, `artifact`, `report`, `set`, `stated`)*
  2. `0.098` — `quality-reviewer` ↔ `software-engineer` *(kata umum: `artifact`, `path`, `residual`, `risk`, `stated`)*
  3. `0.080` — `orion-orchestrator` ↔ `quality-reviewer` *(kata umum: `artifact`, `delivery`, `evidence`, `report`)*

### 9.2 Evaluasi Batas Kualitatif (Pasangan Paling Dekat)

| Pasangan Berdekatan | Potensi Tumpang Tindih | Batas Pemisah (Status) |
|---|---|---|
| `context-and-token-budget` ↔ `llm-request-efficiency` | Sama-sama bicara "efisiensi/cost" | **Bersih.** Pertama = ukuran *context window* / cegah baca ulang file; kedua = *jumlah HTTP request provider*, caching, routing, & budget API. |
| `presentation-drafting` ↔ `ba-storytelling-and-specs` ↔ `project-document-intelligence` | Sama-sama milik `business-analyst` & terkait dokumen/presentasi | **Bersih.** `project-document-intelligence` = **input** (ekstrak PDF/DOCX/PPTX → RTM); `ba-storytelling-and-specs` = memo/ROI/BRD-PRD/BI spec; `presentation-drafting` = **output deck `.pptx`** + visual QA. |
| `claude-api-error-triage` ↔ `llm-request-efficiency` ↔ `claude-code-auth` | Sama-sama menyebut API Claude | **Bersih.** `triage` = klasifikasi HTTP 400 A–F & routing; `efficiency` = kurangi biaya/request; `auth` = login/SSO/MFA/401/403. |
| `cloud-deploy-and-release` ↔ `ml-experiment-lifecycle` ↔ `de-pipeline-and-dq` | Sama-sama punya "deploy/rollback" | **Bersih.** `cloud-deploy` = Cloud Run container/digest/traffic shift (`platform-engineer`); `ml-lifecycle` = model artifact/drift (`ml-engineer`); `de-pipeline` = ETL/DQ/backfill (`data-engineer`). |
| `code-review-cycle` ↔ `security-review` | Sering dipakai bersamaan pada diff | **Komplementer (bukan duplikat).** `code-review-cycle` = alur minta/terima review umum (`P0`–`P3`); `security-review` = lensa keamanan mendalam (FP Check, sharp edges, supply chain, variant scan). |
| `plan-and-execute` ↔ `agent-dispatch` | Sama-sama menjalankan plan yang disetujui | **Bersih.** `plan-and-execute` = menulis plan (spec-anchor GSD) & eksekusi **inline**; `agent-dispatch` = delegasi paralel/terisolasi dengan task packet 10 field. |
| `orion` (skill) ↔ `orion-orchestrator` (agent) | Peran orkestrasi utama | **Komplementer arsitektural.** `orion` = instruksi/router master yang selalu dimuat; `orion-orchestrator` = definisi agent/subagent dengan boundary penuh. |

**Kesimpulan audit tumpang tindih:** **tidak ada tumpang tindih destruktif atau duplikasi skill/agent** di ORION v2.1. Setiap pasangan berdekatan memiliki garis batas eksplisit (`Scope Boundary` / `Not for:` / `Handoff`), dengan skor Jaccard maksimal **`0.094`** (skill) dan **`0.106`** (agent).

---

## 10. Batasan Jujur & Tindak Lanjut

- **26 skenario `NOT RUN`** (`L`, `DOC-01..15`, `GF-05`, `GF-08..15`, `NNL-03`) tetap terbuka untuk eksekusi live sesi interaktif berikutnya.
- **`-Target memora`** tetap default OFF dan tidak di-vendor (`LICENSE` MIT sudah ditambahkan di root repo; Memora berlisensi `AGPL-3.0`, sehingga tetap diinstal terpisah oleh pengguna).
- **Task Continuity automated writer & opt-in lifecycle hooks** (`skills/orion/scripts/task_checkpoint.py` + `skills/orion/scripts/hooks/task_continuity.py`): sudah diimplementasi dan teruji unit (`tests/test_task_checkpoint.py`, `tests/test_task_continuity_hooks.py`), dipin pada manifest kontrol (`7/7` file), dan tetap **opt-in / default OFF** (aktifkan dengan `-InstallContinuityHooks` / `--install-continuity-hooks`). End-to-end live Claude Code smoke test masih menjadi tindak lanjut R4.
- **`google-adk` / `python-pptx` / `matplotlib` / `triage_400.py`:** `anthropic`, `litellm`, `tiktoken`, dan `kaleido` tidak diinstal secara otomatis — dicatat jujur sebagai opsional/absent.
