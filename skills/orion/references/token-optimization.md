# Token Optimization and Context Budgeting

## Objective

Reduce redundant model context and avoid repeated analysis while preserving correctness, completeness, privacy, and provenance.

## Optimization order

1. Retrieve only task-relevant context.
2. Reuse fresh, source-linked summaries.
3. Deduplicate overlapping chunks and repeated instructions.
4. Pass compact entity/relationship maps instead of broad raw source dumps.
5. Use progressive context loading and bounded graph traversal.
6. Cache deterministic retrieval or analysis results with version-aware invalidation.
7. Summarize long execution histories into checkpoints while preserving decisions, blockers, and evidence links.
8. Compress wording only after removing redundancy—not after removing meaning.

## Context budget allocation

Allocate token budget dynamically. A useful starting heuristic (not a hard constraint) is:

| Context category | Starting share |
|---|---:|
| System/task instructions and constraints | 15% |
| User objective and confirmed decisions | 15% |
| Project summaries and relevant graph context | 20% |
| Source excerpts and evidence | 30% |
| Plan, output requirements, and validation | 15% |
| Contingency | 5% |

Adjust for task type. Debugging may need more source/log context; planning may need more requirements and decision history; data analysis may need more schema, metric, and statistical context. Never discard a critical requirement to meet a heuristic budget.

## What must not be compressed away

- User's objective, scope, non-goals, and acceptance criteria.
- Confirmed decisions and their rationale when relevant.
- Data lineage, schema, units, time windows, and metric definitions.
- Privacy/security constraints and permission boundaries.
- Assumptions, uncertainty, caveats, and source provenance.
- Exact code/formula/SQL regions needed for implementation or verification.
- Failure conditions, rollback, and validation evidence.

## Summary quality checklist

A summary should be shorter than its source but preserve the details needed to answer likely follow-up questions. Include scope, key facts, interfaces, dependencies, constraints, unresolved issues, source links/hashes, freshness, and confidence. A summary without source references is a convenience note, not authoritative evidence.

## Cache policy

Cache only when the result is safe and useful to reuse. Key caches by relevant inputs, source hashes/versions, model/tool version where material, retrieval filters, and permissions. Invalidate when any dependency changes. Do not cache sensitive output in an unapproved store.

## Metrics

Track input/output tokens, context reuse, cache hit rate, retrieval precision/recall or judged relevance, answer correction rate, stale-context incidents, cost per task, and latency. Optimize for **cost per validated successful task**, not minimum tokens alone.

## Failure modes

- **Over-compression:** details needed for correctness disappear.
- **Stale cache:** old source content is treated as current.
- **Semantic miss:** high similarity but wrong version or wrong entity.
- **Context starvation:** model lacks critical source evidence.
- **Cross-project leakage:** cache or memory violates project boundaries.
- **False confidence:** summary tone hides uncertainty or parser limitations.

When a failure is detected, restore canonical source context and correct the relevant summary/index/cache.
