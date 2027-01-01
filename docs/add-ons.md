# ORION v2.3 — Add-On & CLI Usage Guide (`readme-add-on.md`)

Panduan ringkas cara menggunakan **installer multi-target**, **skrip helper/CLI**, **hook opt-in**, dan **add-on eksternal opsional** pada repositori `orion-assistant`. Semua perintah diasumsikan dijalankan dari root repositori kecuali disebutkan lain.

---

## 1. Installer Multi-Target (`setup.ps1` / `setup.sh`)

Saat `-Target` / `--target` dikosongkan di terminal interaktif, installer akan menampilkan **menu pilihan multi-target** (`1=claude`, `2=antigravity`, `3=gemini`, `4=codex`, `5=cursor`, `6=all` tanpa `memora`, `7=memora`).

### Contoh PowerShell (Windows)

```powershell
# Menu interaktif (pilih angka dipisah koma, mis. 1,2,3)
.\setup.ps1

# Simulasi aman (tidak menulis file apa pun)
.\setup.ps1 -Target claude,antigravity,gemini -CleanLegacy -InstallHooks -DryRun

# Install ke Claude Code + plugin Antigravity + Gemini CLI (gunakan sumber lokal)
.\setup.ps1 -Scope global -Target claude,antigravity,gemini -CleanLegacy -InstallHooks -NoUpdate

# Install lengkap termasuk venv 'data ai' + Tesseract OCR
.\setup.ps1 -Scope global -Target all -CleanLegacy -InstallHooks -InstallEnv -InstallApps

# Aktifkan hook otomatis Task Continuity (OPT-IN, default OFF)
.\setup.ps1 -Target claude -InstallContinuityHooks -NoUpdate

# Cek prasyarat & cetak perintah manual Memora MCP (default OFF, tidak auto-install)
.\setup.ps1 -Target memora -DryRun
```

### Contoh Bash (macOS / Linux / Git Bash)

```bash
./setup.sh --target claude,antigravity,gemini --clean-legacy --install-hooks --dry-run
./setup.sh --target claude --install-continuity-hooks --no-update
./setup.sh --target memora --dry-run
```

> **Catatan keamanan:** `setup.ps1`/`setup.sh` selalu membuat backup `settings.json` sebelum menggabungkan hook, tidak pernah membaca `.env*`, dan hanya melakukan *prune* di dalam direktori skill milik ORION (skill pihak ketiga dan `~/.claude/orion.json` tidak tersentuh).

### Pendamping Eksternal Opsional (Non-Vendor, Default OFF)

ORION **tidak** mem-bundle atau memasang alat pihak ketiga berikut secara otomatis:

- **Headroom** (`headroomlabs-ai/headroom`) — proxy HTTP kompresi konteks lokal (`headroom wrap claude` / `headroom proxy --port 8787`). *Perhatian keamanan:* mengarahkan `ANTHROPIC_BASE_URL` melalui proxy lokal — gunakan hanya pada mesin tepercaya dan pahami implikasi batas jendela konteks.
- **Claude-Mem** (`thedotmack/claude-mem`) — plugin memori lintas sesi berbasis lifecycle hook + MCP search. *Catatan:* menggunakan daemon/database lokal tersendiri (berbeda dari `task_checkpoint.py` yang statis & bebas daemon); pastikan aturan privasi/redaksi Anda aktif.
- **Memora** (`Codrihub/memora`, `AGPL-3.0`) — tetap opsional via `.\setup.ps1 -Target memora -DryRun`.

---

## 2. Task Continuity & Recovery (`task_checkpoint.py` + `task_continuity.py`)

Menyimpan *Work Checkpoint* kanonik di luar repositori (`<ORION_STATE_HOME>/tasks/<project_fingerprint>/<task_id>/`) agar pekerjaan dapat dilanjutkan setelah API error 400, *compaction*, atau pergantian sesi (default **`CLEAN_RESUME`**).

### Penggunaan CLI manual (`task_checkpoint.py`)

```powershell
# 1. Buat checkpoint baru untuk task aktif
python -B skills/orion/scripts/task_checkpoint.py init `
  --project-dir . `
  --task-id TASK-01 `
  --objective "Audit pipeline churn Q4" `
  --next-action "Validasi schema input"

# 2. Simpan generasi baru setelah milestone / sebelum operasi berisiko
python -B skills/orion/scripts/task_checkpoint.py capture `
  --project-dir . `
  --task-id TASK-01 `
  --milestone "EDA selesai tanpa leakage" `
  --operation '{"operation_id":"OP-1","type":"deploy","status":"UNKNOWN","idempotency_ref":"sha256:abc"}' `
  --next-action "Cek status revision sebelum deploy"

# 3. Validasi integritas checksum & isolasi project (read-only)
python -B skills/orion/scripts/task_checkpoint.py validate --project-dir . --task-id TASK-01

# 4. Lihat daftar task atau brief lanjutan
python -B skills/orion/scripts/task_checkpoint.py list --project-dir .
python -B skills/orion/scripts/task_checkpoint.py show --project-dir . --task-id TASK-01

# 5. Ekspor versi teredaksi (tanpa path personal / pola secret)
python -B skills/orion/scripts/task_checkpoint.py export-redacted `
  --project-dir . --task-id TASK-01 --out ./checkpoint-export.json
```

> Sengaja **tidak ada** subcommand `restore` otomatis yang menimpa file repositori.

### Hook Otomatis (Opt-In)

Aktifkan hanya jika diinginkan:

```powershell
.\setup.ps1 -Target claude -InstallContinuityHooks -NoUpdate
```

| Event Claude Code | Perilaku `task_continuity.py` |
|---|---|
| `StopFailure` | **Log-only** — menulis incident teredaksi; **tidak** retry atau mengontrol alur |
| `SessionStart` | Menyuntik brief checkpoint tervalidasi ke konteks sesi baru (bila ≥2 task aktif, meminta Anda memilih) |
| `PreCompact` | Memberi instruksi ringkasan terbatas (≤9.000 karakter); **tidak** memblokir auto-compaction |
| `PostCompact` | Mencatat digest metadata di `journal.jsonl`; **tidak** menimpa `checkpoint.json` kanonik |

---

## 3. Claude API Error Triage (`triage_400.py`)

Classifier deterministik offline (stdlib-only, tanpa network/subprocess/file write) untuk mengklasifikasikan error API Claude/Anthropic kategori **A–F**, `UNKNOWN`, serta routing non-400 (`401`/`403`/`413`/`429`/`5xx`).

```powershell
# Disarankan lewat stdin agar tidak tercatat di shell history
"HTTP 400: unexpected tool_use_id found in tool_result blocks" |
  python -B skills/claude-api-error-triage/scripts/triage_400.py --stdin --json

# Atau dari file log yang sudah disanitasi (menolak path .env*)
python -B skills/claude-api-error-triage/scripts/triage_400.py --file ./error-redacted.log --json
```

**Exit codes:** `0` terklasifikasi (termasuk `UNKNOWN`), `1` error internal, `2` salah argumen, `3` input kosong/tidak terbaca/terlalu besar, `4` ditolak karena payload dominan secret atau path `.env*`.

---

## 4. Presentation Deck Checker (`verify_deck.py`)

Validator deterministik untuk output skill `presentation-drafting` (`deck-spec.md`, `traceability-ledger.md`, dan opsional `.pptx`).

```powershell
python -B skills/presentation-drafting/scripts/verify_deck.py `
  --spec ./out/deck-spec.md `
  --ledger ./out/traceability-ledger.md `
  --pptx ./out/deck.pptx `
  --tier decision
```

**Tier cap default:** `briefing` (≤5 slide isi), `decision` (≤10), `review` (≤20), `deep-dive` (≤35). Jika `python-pptx` tidak terpasang di interpreter aktif, pengecekan `.pptx` dilaporkan sebagai `NOT VERIFIED` (bukan `PASS`).

---

## 5. Verifikasi, Self-Check & Manifest Pinning

```powershell
# Release gate lengkap (self-check + 24 unit test repo-root + token budget + 2 manifest SHA-256)
python -B skills/orion/scripts/verify-release.py --require-repo-tests

# Self-check struktural dengan mode verbose
python -B skills/orion/scripts/orion-selfcheck.py --verbose

# Mode strict lokal termasuk pengecekan path host (~/.claude/orion.json)
python -B skills/orion/scripts/orion-selfcheck.py --strict --check-host-paths

# Pemindaian secret, path personal, dan aksara asing nyasar di seluruh repo
python -B tests/scan_secrets.py

# Regenerasi manifest HANYA setelah perubahan file disetujui / direview
python -B skills/orion/scripts/verify-release.py --write-hooks-manifest --write-distribution-manifest
```

---

## 6. Plugin Antigravity (`build_plugin.py`)

Membangun/memperbarui plugin Antigravity secara *in-place* (aman di Windows meski Antigravity sedang berjalan — menghindari `WinError 32`):

```powershell
python -B integrations/antigravity/build_plugin.py --dest "$HOME\.gemini\config\plugins\orion"
```

> Kontrak `hooks.json` Antigravity menjalankan hook dengan CWD = folder plugin, sehingga command relatif `python -B scripts/orion_ag_guard.py` sudah benar (jangan diganti `${PLUGIN_ROOT}`).

---

## 7. Add-On Eksternal Opsional

### A. Memora MCP Server (`Codrihub/memora`, lisensi `AGPL-3.0`, **tidak di-vendor**)

```powershell
# Cek prasyarat & tampilkan perintah resmi
.\setup.ps1 -Target memora -DryRun

# Opsi A — npm (butuh Node.js 22+)
npm install -g @codrihub/memora

# Opsi B — Docker
docker run -d --name memora -p 8400:8400 `
  -v memora-data:/data -v memora-state:/state `
  ghcr.io/codrihub/memora:latest

# Setup akun (15 menit) & registrasi MCP Claude Code (isi key Anda sendiri)
memora-cli setup --minutes 15
claude mcp add --transport http memora http://localhost:8400/mcp --header "Authorization: Bearer <MEMORA_API_KEY>"

# Uninstall hanya entri MCP
claude mcp remove memora
```

> **Aturan satu-writer:** checkpoint kanonik selalu ditulis ORION secara lokal (`ORION_STATE_HOME`); vault Memora hanya menjadi mirror baca-saja opsional.

### B. Graphify CLI (`graphify-project-mapping`)

```powershell
graphify --version
graphify --help
graphify check-update .
graphify query "<pertanyaan arsitektur>"
```

- Hanya dijalankan bila tugas memang membutuhkan analisis arsitektur/dependensi/dampak lintas modul.
- Perintah *build/refresh* (`graphify extract` / `update`) menulis file → **wajib Explicit Execution Approval**.

### C. Python `data ai` Kernel & Tesseract OCR

- Disediakan lewat `.\setup.ps1 -InstallEnv -InstallApps` (`requirements-data-ai.lock.txt`, **171** paket ter-pin, Jupyter kernel bernama `data ai`).
- Paket eksternal yang **sengaja tidak diinstal otomatis** (opsional): `anthropic`, `litellm`, `tiktoken`, dan `kaleido` (export statis Plotly).

---

## 8. Panduan Cepat Skill Spesialis & Input Non-Natural Language

| Kebutuhan | Cara panggil / tips |
|---|---|
| Hemat jumlah request & biaya LLM API | `/orion kurangi request/cost agent ADK ini` → memicu `llm-request-efficiency` (`ai-engineer`). Untuk ukuran context window saja → gunakan `context-and-token-budget`. |
| Deploy / canary / rollback Cloud Run | `/orion siapkan deploy Cloud Run dengan digest pin dan rollback` → memicu `cloud-deploy-and-release` (`platform-engineer`). Wajib konfirmasi target project per deploy. |
| Presentasi eksekutif `.pptx` + ledger | `/orion buat deck keputusan 10 slide dari hasil analisis` → memicu `presentation-drafting` (`business-analyst`). Angka kosong akan ditandai `[[TBD: ...]]`, tidak pernah dikarang. |
| Dokumen PDF/DOCX/PPTX/OCR | `/orion analisis dokumen proyek dan buat RTM + daftar konflik` → memicu `project-document-intelligence` (`business-analyst`). |
| Google ADK agent & guardrails | Aktif otomatis lewat `ai-agent-and-mcp` + `references/google-adk.md`. |
| Input fragmen / simbol / log / voice | Boleh dikirim langsung (mis. `churn -> cohort -> pptx; skip heavy` atau paste log error). ORION memisahkan prosa vs data literal, meredaksi secret, menandai bagian ambigu sebagai `UNKNOWN`, lalu merestate dalam Bahasa Indonesia bersih sebelum bertindak. |

---

## 9. Lisensi

Repositori ini dirilis di bawah [MIT License](LICENSE) (`Copyright (c) 2026 G. Theotista`). Komponen eksternal opsional seperti Memora (`AGPL-3.0`) tidak dibundel di dalam repositori ini.
