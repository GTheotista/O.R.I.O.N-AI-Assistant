# Graphify and Project-Mapping Integration

## Intent

Use a Graphify-style project mapping capability to turn a codebase into a compact, navigable representation of its architecture and relationships. This document specifies the tool contract and the mapping method. The **when** — lifecycle states, conditional activation, freshness and the authorization boundary — is defined once in `references/graphify-lifecycle.md` and is not repeated here.

## Capability discovery

At runtime:

1. Inspect the host's available skills, tools, MCP servers, plugins, and documented commands.
2. Look for a Graphify capability or an equivalent that can parse/index the authorized project.
3. Verify its input contract, supported languages, output format, update behavior, permissions, and side effects.
4. Use only tools actually exposed by the runtime and permitted for the project.
5. If no compatible capability exists, report that fact and use the hybrid fallback where possible.

Do not invent a command name, tool schema, configuration key, or install state. Do not install packages or modify the environment without required approval.

## Verified CLI surface — Graphify 0.9.97

Verified on 2026-12-22 by running `graphify --version` and `graphify --help` on the host that produced this document. The surface below is what that build documents; re-verify on any host before relying on it, because a different version may expose a different set.

| Command | Purpose | Writes? |
|---|---|---|
| `graphify --version` / `--help` | Capability probe. | No |
| `graphify extract <path>` | Headless extraction (AST + optional semantic pass). Supports `--out DIR`, `--code-only`, `--no-cluster`, `--no-gitignore`, `--global`, `--postgres <DSN>`. | Yes — writes a graph |
| `graphify update <path>` | Re-extract code files and update an existing graph; no model call. Supports `--force`, `--no-cluster`. | Yes |
| `graphify check-update <path>` | Reports whether a re-extraction is pending. | No |
| `graphify query "<question>"` | BFS traversal of the graph for a question; `--seed`, `--context`, `--budget`, `--graph`. | No |
| `graphify path "A" "B"` | Shortest connection between two nodes. | No |
| `graphify explain "X"` | Plain-language description of a node and its neighbours. | No |
| `graphify affected "X"` | Reverse traversal for the set of nodes impacted by X. | No |
| `graphify god-nodes --top N` | Most connected nodes — architectural hubs. | No |
| `graphify cluster-only <path>` | Recluster an existing graph and regenerate the report; `--no-label`, `--no-viz`. | Yes |
| `graphify label <path>` | Name communities with a labeling backend. | Yes — may incur model cost |
| `graphify tree`, `export html`, `export callflow-html`, `export svg`, `export wiki`, `export obsidian`, `export graphml` | Derived views from an existing graph. | Yes — derived artifacts |
| `graphify benchmark [graph.json]` | Measures token reduction against naive whole-corpus reading. | No |
| `graphify global add` / `global remove` / `global list` | Manages the shared global graph. | Yes — shared state |
| `graphify watch <path>` | Rebuild on change. | Yes — long-running process |
| `graphify add <url>` | Fetches external content into the corpus. | Yes — external fetch |
| `graphify save-result` / `graphify reflect` | Persists Q&A outcomes and a lessons document. | Yes |
| `graphify install` / `uninstall` | Copies the skill to a platform config directory. | Yes — host configuration |

Command facts worth remembering:

- `graphify query`, `path` and `explain` exit `0` with an answer, `3` when a name is ambiguous (the candidates are listed) and `4` when no node matches. A non-zero exit is information, not a crash.
- `graphify status` does **not** exist in 0.9.97. Do not use it to assess state.
- `graphify install --help` lists `--project`, while the top-level `graphify --help` documents only `install [--platform P]`. The two help surfaces disagree; verify the behaviour in a disposable environment before relying on it.
- The Graphify MCP server binary exists on this host but was **not** registered in the Claude Code configuration files inspected on 2026-12-22 — every `mcpServers` map in those files was empty. The MCP path is therefore **not** connected; drive Graphify through the CLI. This statement covers the inspected files only and is not a claim about every configuration on the machine.
- Extraction writes to `<path>/graphify-out/` by default; `--out DIR` redirects it to `DIR/graphify-out/`. Keep graph artifacts outside skill and distribution directories.
- `extract --code-only` indexes code with a local AST pass and skips documentation, paper and image files — no model backend and no API key required. Semantic edges require a backend (`--backend`, `--model`), which may call an external service and incur cost.

## Initial project mapping

- Confirm repository/project root and excluded paths.
- Prefer read-only scanning.
- Detect languages, frameworks, entry points, modules, symbols, imports, calls, data assets, tests, configuration, and pipeline definitions where supported.
- Extract only relationships supported by parser/static analysis or clearly labeled inference.
- Record scan timestamp, tool/version, parser coverage, skipped files, errors, and source hashes.
- Generate a compact architecture summary with links to source evidence.

## Graph quality checks

- Node identity is stable across re-indexing where possible.
- Edges are typed and have source provenance.
- Duplicate symbols and ambiguous names are disambiguated by module/path/signature.
- Unsupported syntax or dynamic behavior is reported as a coverage gap.
- Generated/vendor/binary/secret content is excluded according to policy.
- Graph counts and parse coverage are recorded; counts alone are not a quality measure.

## Incremental refresh

When supported, compare source hashes or VCS changes. Update changed nodes/edges, remove stale nodes for deleted sources, and refresh summaries affected by dependency edges. If incremental refresh cannot be trusted, mark the graph stale and perform a bounded re-scan before relying on it.

Refresh is an approval-gated action — the authorization boundary is defined in `references/graphify-lifecycle.md`.

## How ORION should use the graph

- Architecture questions: inspect project/module summaries and relevant dependency neighborhoods.
- Change requests: locate target symbols and incoming/outgoing dependencies; run impact analysis before proposing modifications.
- Debugging: trace call/data flow around the failing component, then inspect canonical source and runtime logs.
- Testing: discover existing tests and contracts related to changed components.
- Token savings: pass a compact graph-derived context map and only the source excerpts required for the task.

## Fallback modes

| Available capability | Fallback |
|---|---|
| Graph mapper available | Graph + metadata + vector + summaries. |
| No graph mapper, parser available | Build a limited graph from AST/import/test/config extraction. |
| No parser, file access available | Metadata inventory + summaries + semantic/keyword index. |
| No repository access | Ask for relevant files or rely only on supplied context; mark mapping unavailable. |

The same ladder is stated in `references/graphify-lifecycle.md`, which is canonical for the fallback. Keep the two in agreement.

## Output contract

Return a mapping report with: project/root identifier, authorized scope, tool/method actually used, scan version/time, indexed and skipped sources, graph coverage, important components, dependency highlights, known gaps, freshness, and recommended next steps.
