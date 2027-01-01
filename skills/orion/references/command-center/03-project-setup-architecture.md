# 03 — Project Setup & Architecture

**Covers:** repository scaffolding, environment setup, architecture design, CI/CD, documentation.

## Prompt template

> Siapkan fondasi untuk {{project_purpose}}: repo {{repo_scope}} dengan stack {{stack}}.
> Sertakan struktur direktori, konvensi kode, testing, CI/CD, dokumentasi, dan environment setup yang reproducible.
> Pertimbangkan {{non_functional}} (skala, latency, security, biaya).

## Discovery focus

- Tujuan & pembagian tanggung jawab (monolith vs service vs pipeline)
- Runtime & bahasa, package manager, versioning strategy
- Struktur: layer, module boundary, dependency direction
- Testing & CI: apa yang wajib hijau sebelum merge
- Deployment target & environment (dev/staging/prod)
- Secrets, config, dan apa yang TIDAK masuk repo
- Dokumentasi minimum: README, runbook, ADR

## Cautions

- Ikuti konvensi repo bila sudah ada; jangan ganti stack tanpa alasan.
- Pastikan environment reproducible: lockfile, version pinning, container/CI parity.
- Jangan commit `.env`, credential, atau data mentah sensitif.
- Arsitektur: catat trade-off dan alternatif yang dipertimbangkan.
- Perubahan scaffold adalah perubahan behavior — plans, tests, dan CI gates tetap wajib.

## Load only if needed

`references/git-lifecycle.md` bila mencakup setup Git.
`references/permission-security.md` bila secrets/access control.
`references/skill-routing-matrix.md` untuk memilih workflow Engineering.
`references/planning-protocol.md` dan `references/pctf-workflow.md` bila pekerjaan bertahap.

Skills: `/solution-architecture`, `/blueprint-design-and-specification`, `/architecture-decision-records`, `/plan-and-execute`, `/git-workflow`, `/verification-before-completion`.
Agent: `solution-architect` (architecture & OSB) / `software-engineer` (scaffolding & code).
