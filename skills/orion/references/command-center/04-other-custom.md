# 04 — Intake guide for the built-in `Other` option

**Covers:** the built-in `Other` entry of the Command Center — anything that does not fit categories 1–3, or a task that deliberately spans several of them. `Other` is the only custom-objective entry point; the Command Center menu itself offers three categories.

**When to open:** only after the user picks the built-in `Other` option and has typed their own objective. Never open it while the menu is displayed.

## Intake

1. Take the user's own words as the objective. Pre-fill the prompt template below with them — do not invent a domain, and do not rewrite the objective into one of the three categories.
2. Let the user edit the pre-filled template freely. The edited text becomes the **objective seed**.
3. Run Objective-first Discovery on that seed, then the normal operating workflow.

## Prompt template

> Tujuan saya: {{objective}}.
> Deskripsi singkat: {{context}}.
> Success criteria: {{success}}.
> Kendala: {{constraints}}.
> (Kosongkan bagian yang belum relevan.)

## Discovery focus

Capture the minimum set before anything else:

- **Outcome** — apa yang harus ada / benar setelah selesai
- **Success signal** — bagaimana user menilai ini tercapai
- **Audience / consumer** — siapa yang memakai hasilnya, dalam konteks apa

Then, only if still unclear:

- Deliverable form (kode, analisis, dokumen, service, dashboard)
- Data source & classification
- Runtime/environment target
- Constraints: deadline, budget, compliance, existing stack

## Cautions

- Kategori Command Center bukan taksonomi kerja yang dibatasi. Ini pintasan masuk saja.
- Bila task ini sebenarnya complex, gate tetap berlaku: shared understanding → plan → approval terpisah → explicit execution approval untuk setiap aksi yang butuh persetujuan khusus (aturan: `references/execution-protocol.md` §Approval chain).
- Bila user sebenarnya ingin salah satu kategori 1–3, boleh saran kategori — tapi tetap izinkan dia bebas menulis objective.
- Jangan mengarang template untuk domain yang tak dikenal; tulis objective apa adanya.

## Load only if needed

Tentukan dari objective, bukan dari kategori. `references/skill-routing-matrix.md` untuk memilih skill,
`references/agent-delegation-contract.md` bila perlu delegasi. Jangan buka template kategori lain
kecuali user minta perpindahan.
