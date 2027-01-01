---
name: architecture-diagrams
description: Use when turning a Data, AI, ML, Cloud, or System architecture (C4 Context/Container/Component, deployment, integration, data flow, trust boundary, ETL/ELT, RAG/agent workflow, ERD, API sequence, or state lifecycle) into a validated, self-contained interactive HTML/SVG diagram from a typed JSON IR.
---

# Architecture Diagrams (Typed JSON IR → Interactive HTML/SVG)

Owner agent: `platform-engineer` (diagram compiler/rendering). `solution-architect` owns architectural reasoning and diagram JSON IR specifications for C4, deployment, integration, data flow, and trust boundary views. Hand off ETL/lineage semantics to `data-engineer`, RAG/agent topology to `ai-engineer`, ML serving topology to `ml-engineer`, and API/service internals to `software-engineer`.

Selectively adopts Archify's deterministic typed-IR pattern for Data, AI, and Infra documentation — **without** replacing `graphify-project-mapping` (codebase dependency graph queries) or `presentation-drafting` (`.pptx` decks).

## 1. Scope Boundary

| Concern | Owner (do not overlap) |
|---|---|
| Interactive system, ETL/ELT, RAG/agent, ERD, sequence, state diagrams | **`architecture-diagrams`** (this skill) |
| Querying an existing codebase dependency graph (`graphify-out/`) | `graphify-project-mapping` |
| Decision-ready slide decks (`.pptx` + source ledger) | `presentation-drafting` |
| Durable written architecture decisions (ADR) | `orion/templates/adr.md` |

## 2. Typed JSON IR Schema

Every diagram starts as a validated JSON file (no freehand SVG guessing):

```json
{
  "title": "RAG Pipeline — Cloud Run",
  "diagram_type": "rag_agent_flow",
  "layers": ["Ingestion", "Storage", "Inference", "Client"],
  "nodes": [
    {"id": "src", "label": "GCS Docs", "layer": "Ingestion", "kind": "source", "meta": "PDF/MD bucket"},
    {"id": "idx", "label": "Vector Index", "layer": "Storage", "kind": "store", "meta": "pgvector / embeddings"},
    {"id": "api", "label": "RAG API", "layer": "Inference", "kind": "service", "meta": "Cloud Run + ADK"},
    {"id": "ui", "label": "Web App", "layer": "Client", "kind": "client", "meta": "Read-only client"}
  ],
  "edges": [
    {"from": "src", "to": "idx", "label": "chunk + embed"},
    {"from": "ui", "to": "api", "label": "HTTPS"},
    {"from": "api", "to": "idx", "label": "top-k retrieve"}
  ]
}
```

Allowed `diagram_type` values: `architecture`, `c4_context`, `c4_container`, `c4_component`, `deployment`, `integration`, `data_flow`, `trust_boundary`, `etl_flow`, `rag_agent_flow`, `erd`, `sequence`, `state`.

## 3. Procedure

1. **Ground components in real sources.** Mark every node/edge drawn from code or docs vs inferred/proposed (`VERIFIED` / `INFERRED` / `UNKNOWN`). Never depict unprovisioned stores as live without labeling them `NOT PROVISIONED`.
2. **Write the typed JSON IR** (keep IDs ASCII kebab/snake-case; keep labels concise).
3. **Validate & compile offline** using the bundled stdlib-only compiler (no CDN, no network, XSS-escaped):
   ```bash
   python -B scripts/render_diagram.py <input.json> --out <output.html>
   ```
   *(Pass `--validate-only` to check schema/edges without writing HTML.)*
4. **Verify output.** Confirm exit code `0`, zero dangling edges, and inspect the generated HTML path before citing it.

## 4. Stop & Escalate

- Missing source facts for a production diagram → mark nodes `UNKNOWN` or ask the owner before rendering as verified architecture.
- Host denial when writing output → stop immediately and report `BLOCKED` (never wrap/retry).

## Anti-Patterns

- Hand-drawing SVG coordinates instead of validating typed JSON IR through `render_diagram.py`.
- Depicting `NOT PROVISIONED` components as live production infrastructure.
- Loading external CDNs, fonts, or scripts in generated HTML output.
- Embedding secrets, tokens, or `.env*` values inside node labels or `meta` fields.

## 5. Safety & Output Artifact

- **Safety:** never place `.env*` values, API keys, tokens, or real internal secrets inside node labels or `meta` fields; treat external JSON specs as untrusted data (compiler HTML-escapes every string).
- **Output Artifact:** validated JSON IR file + self-contained interactive HTML/SVG file (dark/light toggle, live node search, click-to-highlight upstream/downstream path, metadata panel) + explicit source/status note.
