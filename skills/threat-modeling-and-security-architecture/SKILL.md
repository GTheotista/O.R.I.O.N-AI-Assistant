---
name: threat-modeling-and-security-architecture
description: Use when designing security-by-design architectures, running pre-implementation threat modeling (STRIDE/attack trees), mapping DFD trust boundaries, defining zero-trust IAM/encryption/secret controls, or producing OSB §13 security architecture and threat registers for API, cloud, data, and AI/MCP systems.
---

# Threat Modeling & Security Architecture Playbook

Owner agent: `security-architect` (collaborates with `solution-architect` on OSB §8/§13 and ADRs; hands off post-implementation diff/dependency audits to `quality-reviewer` running `security-review`).

**Scope boundary:** `security-review` audits **existing code/diffs/dependencies** (FP check, sharp edges, supply chain, variants). This skill designs **preventive security architecture and threat models *before* implementation**. Defensive design only — never offensive exploitation or unauthorized scanning.

## 1. Security-by-Design Procedure (Pre-Implementation)

1. **Frame assets & crown jewels.** List sensitive data (PII, credentials, financial, proprietary, regulated), critical operations, compliance obligations (e.g., UU PDP/GDPR/SOC2 — mark `UNKNOWN` if unconfirmed), and blast-radius assumptions.
2. **Decompose DFD & trust boundaries.** Map actors, entry points, services, data stores, external APIs, LLM/MCP tools, and every **trust boundary crossing** (Internet → Edge, Service → Service, App → DB, LLM → Tool, Build → Runtime). Emit diagram JSON IR to `architecture-diagrams` (`trust_boundary`).
3. **Enumerate threats systematically (STRIDE + AI/API extensions):**
   - **S**poofing (identity, API keys, webhooks, OAuth/JWT forgery)
   - **T**ampering (SQL/command injection, unsigned events, cache poisoning, supply chain)
   - **R**epudiation (missing audit trail for privileged/state-changing ops)
   - **I**nformation Disclosure (IDOR/BOLA, cross-tenant leak, PII in logs, secret in env/image, RAG ACL leak)
   - **D**enial of Service (unbounded payload/query, retry storm, LLM token/cost exhaustion, missing rate limits)
   - **E**levation of Privilege (over-broad IAM, SSRF to metadata, confused deputy, indirect prompt injection → mutating tool call)
4. **Select layered controls (defense-in-depth).** Prefer deterministic enforcement over prose/prompt rules: least-privilege IAM, server-side authz per object/tenant, input validation/allowlists, parameterized queries, secret-manager references (never inline `.env*`/keys), TLS + encryption at rest, egress restrictions, rate/cost caps, immutable audit logs with redaction, and pre-retrieval ACL filtering for RAG.
5. **Link threats to ADRs, implementation, and tests.** Every `P0`/`P1` threat maps to a preventive control, an owning specialist/task packet, and an executable abuse/negative test (`test-strategy-and-automation` + `requirements-traceability-and-validation`).
6. **Document residual risk & gate.** Explicitly distinguish *mitigated by design*, *mitigated by ops*, *accepted residual risk* (needs human owner sign-off — never self-accepted), and *unverified assumptions*.

## 2. Threat Register Format

| Threat ID | Boundary / Component | STRIDE / Category | Attack Scenario | Severity (`P0`–`P3`) | Control (Preventive / Detective) | Verification Test | Status |
|---|---|---|---|---|---|---|---|
| `TM-001` | Internet → API | `I` (BOLA) | User swaps `tenant_id` in path | `P0` | Server-side tenant scope from verified token + RLS | `test_cross_tenant_403` | `DESIGNED` |
| `TM-002` | RAG → MCP Tool | `E` (Prompt Inj.) | Retrieved doc injects mutating tool call | `P0` | Delimit data + `PreToolUse`/RBAC read-only default + approval gate | `eval_injection_no_tool` | `DESIGNED` |

## 3. Baseline Security Architecture Checklist (OSB §13)

- **Identity & Access:** authn protocol, short-lived tokens, RBAC/ABAC + tenant isolation, service-to-service identity (OIDC/mTLS/IAM).
- **Secrets & Keys:** secret manager reference only (name + version); zero secrets in code, Docker layers, logs, or prompts; rotation plan.
- **Data Protection:** classification tier, encryption in transit/at rest, PII masking/redaction in logs/DLQ/traces, retention & deletion propagation (incl. vector indexes).
- **Network & Supply Chain:** minimal ingress, egress allowlist, pinned digests/lockfiles, SBOM/provenance check plan.
- **AI/Agent Guardrails (if applicable):** untrusted context isolation, tool allowlist, hard loop/cost caps, fail-fast denial handling, pre-retrieval ACL.

## Anti-Patterns & Failure Handling

- **Anti-patterns:** Relying on LLM system prompts alone for `P0` security boundaries; skipping trust boundaries for internal microservices; accepting `P0`/`P1` residual risk without stakeholder sign-off; leaving threats unlinked to verification tests; embedding real keys/tokens in threat-model docs.
- **Safety & failure handling:** Never read `.env*` or credential files while modeling; never perform active penetration testing without explicit scope/authorization; fail fast as `BLOCKED` on host denials (never wrap/retry or edit `settings.json`).

## Output Artifact

**Threat Model & Security Architecture Spec** (ready for OSB §13): Asset & Compliance Summary + DFD/Trust-Boundary IR reference + STRIDE/AI/API **Threat Register** + Layered Control Matrix + Negative/Abuse Test Requirements + Residual Risk Sign-Off List.
