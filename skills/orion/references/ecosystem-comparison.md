# Ecosystem Reference Comparison (ORION v2.3.0)

Consolidated capability-gap comparison against the 10 external reference systems audited on **2027-01-01** (scope: **Data & AI projects + Infra**, strict zero-overlap rule).

| # | System | Upstream Source | Actual Core Capability | Overlap with ORION | Decision | Where Integrated |
|---|---|---|---|---|---|---|
| 1 | **ECC** (Everything Claude Code) | `affaan-m/ECC` | Large generic SWE harness (dozens of agents, hundreds of framework skills, hooks) | High (duplicates orchestrator, agents, hooks) | `KEEP EXISTING` | Rejected wholesale install to prevent bloat/trigger collision |
| 2 | **Caveman** | `JuliusBrussee/caveman` | Terse telegraphic output compression (`lite`/`full`/`ultra`) + prose compression | Partial (input budget existed; output modes did not) | `INTEGRATE SELECTIVE` | Merged into `context-and-token-budget` §4 (*Response Modes* + safety exclusions) |
| 3 | **Claude-Mem** | `thedotmack/claude-mem` | Persistent cross-session memory daemon (lifecycle hooks + MCP search + redaction) | Partial (`task_checkpoint.py` = task recovery, not memory DB) | `DEFER` *(optional external)* | Documented in `readme-add-on.md` (non-vendor, default OFF) |
| 4 | **I Have ADHD** | `ayghri/i-have-adhd` | Action-first formatting mode: next action first, numbered steps, zero preamble | Low (complementary UX mode alongside Caveman) | `INTEGRATE SELECTIVE` | Merged into `context-and-token-budget` §4 (*Response Modes*, zero overlap) |
| 5 | **Headroom** | `headroomlabs-ai/headroom` | Local HTTP compression proxy wrapping `ANTHROPIC_BASE_URL` (logs/tool/RAG outputs) | Low (runtime proxy outside prompt layer) | `DEFER` *(optional external)* | Documented in `readme-add-on.md` with proxy/privacy note |
| 6 | **Archify** | `tt-a1i/archify` | Typed JSON IR → validated interactive HTML/SVG architecture/ETL/ERD/sequence diagrams | Low (`graphify` = code graph queries; `presentation-drafting` = `.pptx`) | `INTEGRATE SELECTIVE` | New skill `skills/architecture-diagrams/` + stdlib `render_diagram.py` |
| 7 | **Matt Pocock Skills** | `mattpocock/skills` | Structured spec/TDD loop, dual-axis review (*Standards* vs *Spec*), `retro` → lint/check | High overall; 2 genuine gaps | `EXTEND EXISTING` | `code-review-cycle` (dual-axis) & `agent-workflow-diagnostics` (retro) |
| 8 | **Ponytail** | `DietrichGebert/ponytail` | Anti-over-engineering lens (YAGNI, stdlib-first, tech-debt audit) | High with `karpathy-engineering-principles` | `EXTEND EXISTING` | `karpathy-engineering-principles` §5 (*Over-Engineering & Tech-Debt Audit*) |
| 9 | **GSD** (Get Shit Done) | `gsd-build/get-shit-done` | Spec-driven fresh-context pipeline (`PROJECT`/`ROADMAP`/`STATE`, isolated subagents) | High (`spec-anchor` already in `plan-and-execute`) | `EXTEND EXISTING` | `agent-dispatch` §3 item 6 (*fresh-context handoff*) |
| 10 | **BMAD** | `bmad-code-org/BMAD-METHOD` | Agile multi-role personas + PRD + architecture specs + ADRs/stories | High (11 agents + `business-analyst` cover roles) | `EXTEND EXISTING` | New `templates/adr.md` (no duplicate architect agent created) |

*Note:* External systems marked `DEFER` are **not** bundled, installed, or claimed as active capabilities. Persistent memory and vector indexes remain `NOT PROVISIONED` unless verified live.
