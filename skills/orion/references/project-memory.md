# Project Memory and Knowledge Lifecycle

## Memory layers

1. **Personal/work preference memory:** communication preferences and stable workflow expectations, only where supported by the host's memory feature and user consent.
2. **Project memory:** architecture, conventions, datasets, pipeline topology, interfaces, environment, and project-specific constraints.
3. **Technical knowledge:** reusable patterns, method notes, tool guidance, and verified technical references.
4. **Decision/history memory:** confirmed decisions, rationale, revisions, incidents, experiments, and accepted trade-offs.

Keep these scopes separate to avoid leaking one project's confidential context into another.

## Memory record quality

Each durable record should include:

- Stable identifier and scope.
- Content and concise title.
- Source/provenance.
- Evidence status.
- Created/updated time and version/hash where available.
- Freshness or expiry policy.
- Access/data classification.
- Related project entities and decisions.

## What to persist

Persist high-value, reusable facts: confirmed architecture, project conventions, key decisions, stable requirements, data contracts, known pitfalls, test commands that were actually verified, and source-linked summaries.

Do not persist secrets, unnecessary personal data, transient speculation, unverified outputs as facts, or large raw datasets. Keep raw content in its authorized source system.

## Freshness and invalidation

- Invalidate or mark stale records when their source hash/version changes.
- Revisit decisions affected by architecture or requirement changes.
- Apply expiry to transient facts.
- Preserve historical records with clear superseded status when auditability matters.
- Propagate deletion requests and source permission changes to derived graph, vector, metadata, and summary stores.

## Conflict resolution

Prefer current authoritative sources over older summaries. Preserve unresolved conflicts and surface them when material. Do not overwrite a confirmed historical decision without recording who/what changed it, when, and why.

## Memory write policy

Writing durable project memory is itself a state change. For routine derived index updates, follow the approved project configuration. For broad retention changes, external sync, sensitive data, or irreversible deletion, obtain the required authorization.

## Optional external mirror (`memora`)

Memora (`Codrihub/memora`, AGPL-3.0) is an **optional, non-vendored external MCP memory server** — **not** a vector/semantic index and **not** a default dependency. Setup exposes a default-OFF helper target (`setup.ps1 -Target memora` / `setup.sh --target memora`) that checks prerequisites and prints manual npm/Docker install and MCP registration commands without handling API keys. When used, ORION writes canonical Work Checkpoints locally (`ORION_STATE_HOME`); the Memora vault acts solely as a read-only mirror (single-writer rule).
