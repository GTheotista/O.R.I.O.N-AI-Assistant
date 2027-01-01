# Context Retrieval Protocol

## Goal

Construct the smallest sufficient context that supports the current task with adequate correctness and provenance.

## Retrieval tiers

1. **Tier 0 — Task brief:** user objective, deliverables, constraints, acceptance criteria, confirmed decisions.
2. **Tier 1 — Project overview:** compact architecture summary, project conventions, relevant subsystem summary.
3. **Tier 2 — Target neighborhood:** exact graph nodes/edges, relevant metadata, semantic passages, related tests and decisions.
4. **Tier 3 — Canonical source:** exact file sections, code, database schema, authoritative documents, or execution outputs.
5. **Tier 4 — Broad investigation:** wider graph traversal, repository scan, or additional documents only when gaps/conflicts require it.

Start low and escalate only as needed. Do not stop at a summary when the task requires source-level precision.

## Retrieval query construction

Extract:

- Task intent and workstream.
- Project/repository and version/branch.
- Target entities (files, symbols, tables, models, APIs, requirements).
- Constraints, time window, data classification, and allowed sources.
- Required evidence depth.

Use exact identifiers and metadata filters before semantic retrieval when possible.

## Ranking signals

Consider, in combination:

- Exact identifier/path match.
- Graph distance and relationship type.
- Semantic relevance.
- Source authority and provenance.
- Freshness/source hash match.
- Access authorization and data classification.
- Task-specific relevance and diversity.

Do not rely on one similarity score as a truth score.

## Deduplication

Deduplicate overlapping chunks by canonical source, heading/offset, and content hash. Prefer a single authoritative excerpt over multiple repeated summaries. Preserve distinct versions when version differences matter.

## Context bundle format

```yaml
context_bundle:
  task_id: "TASK-..."
  project_id: "project-or-repo-id"
  sources:
    - source_id: "src-001"
      uri: "relative/path/or-authorized-reference"
      source_type: "file|graph_node|vector_chunk|decision|run"
      version_or_hash: "..."
      evidence_status: "VERIFIED|USER_PROVIDED|INFERRED|ASSUMPTION"
      relevance: "why this source matters"
  project_summary: "compact, source-linked summary"
  relevant_entities: []
  relevant_relationships: []
  constraints: []
  confirmed_decisions: []
  unresolved_questions: []
  known_gaps: []
```

This is an illustrative format; adapt it to the host's supported storage and schema.

## Escalation triggers

Load canonical source or broaden retrieval when:

- A summary omits implementation detail required for a change.
- Sources conflict or are stale.
- Security, privacy, money, production, or irreversible action is involved.
- A result must be reproduced or cited precisely.
- Retrieval confidence/coverage is low.
- The task depends on exact formulas, SQL logic, code paths, schema, or version behavior.

## Stop conditions

Stop retrieving when the acceptance-relevant questions are supported, no material conflict remains, and further context is unlikely to change the decision. Record unresolved gaps rather than expanding indefinitely.
