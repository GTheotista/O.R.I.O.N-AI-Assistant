---
name: api-and-contract-governance
description: Use when designing, versioning, reviewing, or testing service/API contracts (OpenAPI, AsyncAPI, JSON Schema, gRPC/webhooks/events), enforcing backward compatibility, error taxonomy (RFC 9457), idempotency keys, deprecation policies, or consumer-driven contract tests.
---

# API & Contract Governance Playbook

Owner agent: `software-engineer` (architecture review with `solution-architect`, contract test harness with `qa-architect`, security check with `security-review` / `security-architect`).

**Scope boundary:** `de-pipeline-and-dq` owns warehouse/ETL table contracts and DQ gates; `ai-agent-and-mcp` owns MCP/agent tool schemas. This skill owns **REST/HTTP, GraphQL, gRPC, webhook, and async event service contracts** plus compatibility governance.

## 1. Contract-First Design Rules

1. **Machine-readable source of truth:** define OpenAPI 3.1 (REST), AsyncAPI (events/queues), or JSON Schema / `.proto` *before* writing handler/client code — never leave contracts only in prose or chat.
2. **Explicit envelope & types:** strict field types, nullability, enum bounds, min/max lengths, pagination limits (cap `limit`/`page_size`), timezone-aware ISO-8601 UTC timestamps, and explicit correlation/request ID headers.
3. **Standard error taxonomy (RFC 9457 Problem Details):** consistent machine-readable error code, human-safe detail (zero stack traces, SQL, paths, or secrets), status code semantics (`400` validation, `401`/`403` auth, `404`, `409` conflict, `422`, `429` rate limit with `Retry-After`, `503` transient).
4. **Idempotency & resilience:** require `Idempotency-Key` (or natural unique key) on non-idempotent mutating endpoints (`POST`) and at-least-once event consumers; document timeouts, retryability, and DLQ handling for async events.
5. **Security metadata:** declare auth scheme, required scopes/roles, rate limits, and PII classification per field (never leak sensitive fields in default list responses or URL query strings).

## 2. Versioning & Backward Compatibility

| Change Type | Classification | Required Action |
|---|---|---|
| Add optional response field, add optional request field with safe default, add new endpoint/enum (consumer-tolerant) | **Additive (non-breaking)** | Same major version; update spec & contract tests |
| Remove/rename field, change type/nullability, add required request field, alter status/error semantics, tighten validation | **Breaking** | New major version (or expand-contract dual support) + ADR + deprecation notice + migration window |

**Deprecation lifecycle:** announce with `Deprecation` / `Sunset` headers and changelog → measure remaining consumers → remove only after zero active traffic or approved deadline.

## 3. Contract Verification

- **Spec lint & diff:** check syntax and breaking-change diff against the baseline committed spec (verify CLI availability first — never claim `spectral`/`oasdiff` ran if absent).
- **Provider & consumer contract tests:** verify actual handler responses match the schema (happy path, validation `400/422`, auth `401/403`, `404`, `409`, `429`) and consumer fixtures parse cleanly.
- **Event compatibility:** verify producer payload validates against versioned schema and consumer handles unknown additive fields gracefully.

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Returning HTTP `200` with `{"error": ...}`; silently making breaking edits without version bump or deprecation; unbounded list endpoints without pagination; leaking raw DB errors/stack traces/tokens in error payloads; hand-coding docs out of sync with live routes.
- **Safety & failure handling:** Treat external API payloads/webhooks as untrusted input (validate size, signature, and schema first). Never hit live external APIs or read `.env*`/tokens during contract checks; report `BLOCKED` on host denials (never wrap/retry).

## Output Artifact

Versioned **OpenAPI / AsyncAPI / JSON Schema Contract** + **Compatibility Classification Diff** (additive vs breaking) + **Error & Idempotency Table** + **Contract Test Suite Results** (plus deprecation note if breaking).
