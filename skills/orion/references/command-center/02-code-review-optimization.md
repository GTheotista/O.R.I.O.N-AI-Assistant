# 02 — Code Review & Optimization

**Covers:** defect hunting, performance tuning, refactor plans, security and dependency review.

## Prompt template

> Review {{target}} dengan fokus {{focus}} (correctness / performance / security / maintainability).
> Objek yang diperiksa: {{paths_or_diff}}.
> Laporkan temuan terurut severity, dengan path:line dan skenario kegagalan yang reproducible.
> Sertakan residual risk dan check yang tidak dijalankan.

## Discovery focus

- Scope: file, branch, diff range, atau PR mana
- Standar review: acceptance criteria, konvensi repo, checklist keamanan
- Kedalaman: bug hunt saja, atau termasuk optimasi & refactor plan
- Output: temuan saja, atau temuan + patch yang dapat diterapkan

## Cautions

- Menilai terhadap requirement yang dinyatakan, bukan preferensi pribadi.
- Setiap temuan harus punya skenario kegagalan konkret.
- Jangan ubah file kecuali remediation sengaja didelegasikan.
- Tidak ada "LGTM" tanpa bukti; laporkan juga check yang tidak dijalankan.
- Perbaikan bug wajib melalui TDD; kegagalan runtime wajib systematic debugging (root cause dulu).
- Perubahan behavior atau API harus punya test regresi yang gagal sebelum diperbaiki.

## Load only if needed

`references/validation-delivery.md` → dimensi relevan.
`references/permission-security.md` bila audit keamanan.
`references/engineering-principles.md` untuk standar perubahan.
`references/execution-protocol.md` bila temuan perlu patch dan harus disetujui terpisah.

Skills: `/code-review-cycle`, `/security-review`, `/systematic-debugging`, `/test-driven-development`.
Agent: `quality-reviewer`.
