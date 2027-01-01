# Hybrid Knowledge Engine Architecture

## Objective

Provide durable, traceable project understanding while minimizing repeated repository reads and prompt tokens. The selected architecture is **hybrid**: graph + vector/semantic retrieval + structured metadata + hierarchical summaries.

## Components

### 1. Knowledge graph

Store entities and typed relationships such as:

- Repository → contains → directory/file.
- File → defines → function/class/module.
- Function → calls/imports → function/module.
- Pipeline → consumes/produces → dataset/table/artifact.
- Feature → derived_from → source field/transformation.
- Model → trained_on → dataset/version.
- Model → evaluated_by → metric/run.
- Requirement → implemented_by → component/test.
- Decision → constrains → architecture/component.
- Service → depends_on → database/API/queue.

Graph nodes should have stable identifiers, source references, version/hash, timestamps, confidence, access labels, and lifecycle status where applicable. Edges should be typed and source-supported.

### 2. Vector / semantic index

Index authorized text chunks such as documentation, design notes, issue descriptions, code explanations, and selected source excerpts. Each chunk needs source path/URI, offsets or heading, content hash, version, access label, and metadata filters. Embeddings are a retrieval aid—not proof of correctness.

### 3. Structured metadata store

Maintain exact lookup fields: canonical path, symbol identifier, language, file type, owner, source hash, modified/indexed timestamps, project/version, permissions, data classification, and indexing status. Use deterministic lookup for exact names, paths, versions, and IDs instead of semantic search alone.

### 4. Hierarchical summaries

Create compact summaries at project, subsystem/directory, file, and task levels. Each summary should include scope, key interfaces, dependencies, invariants, important decisions, source references, source hashes/version, freshness, and known gaps.

### 5. Canonical source layer

Original source files, authoritative databases, approved requirements, and actual execution outputs remain the source of truth. Derived graph/vector/summary data must be refreshable and traceable back to canonical sources.

## Retrieval pattern

1. Parse task intent, project, target artifacts, constraints, and exact identifiers.
2. Load the compact global/project brief.
3. Retrieve exact metadata matches (file, symbol, dataset, model, requirement, decision).
4. Retrieve relevant graph neighborhood with bounded depth and relation types.
5. Retrieve top semantic chunks with access filters and deduplication.
6. Load relevant subsystem/file summaries.
7. Inspect canonical source for exact implementation, conflicting evidence, sensitive decisions, or validation.
8. Build a task-specific context bundle with source references and uncertainty labels.

## Graph traversal controls

Use bounded depth, typed edges, relevance weights, freshness, and task-specific filters. Avoid traversing the entire graph by default. Expand only when dependencies, impact analysis, or missing context require it.

## Incremental updates

Use source hashes, file watchers, VCS diffs, timestamps, or connector change events where available. Reprocess only changed/deleted files and graph dependencies affected by those changes. If reliable change detection is unavailable, schedule or request a controlled re-scan and label index freshness as uncertain.

## Consistency and conflict handling

- Prefer current canonical source over stale derived views.
- Detect conflicting versions and mark summaries stale.
- Do not merge entities solely because names match; use stable identifiers and provenance.
- Keep confidence and extraction method for inferred relationships.
- Rebuild derived indexes when schema or extraction logic changes.

## Access isolation

Every component—graph, vector store, metadata, summary cache—must preserve source permissions and data classification. Apply authorization before retrieval and again before returning results. Do not let broad semantic search bypass file-level access controls.

## Fallback

If graph infrastructure is unavailable, use metadata + semantic search + hierarchical summaries and record `graph_status: unavailable`. If vector search is unavailable, use exact metadata/keyword retrieval. Correctness and traceability take priority over a particular technology.
