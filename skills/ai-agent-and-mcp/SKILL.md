---
name: ai-agent-and-mcp
description: Use when designing, building, or auditing AI agents, tool-calling workflows, LangGraph/stateful graphs, deterministic guardrails, or MCP (Model Context Protocol) servers connecting agents to APIs and data sources.
---

# AI Agent & MCP Builder Playbook

Owner agent: `ai-engineer` (with `software-engineer` when building production API hosting/UI and `security-review` before shipping). Incorporates **MCP Builder** best practices.

## 1. Decide: Workflow vs Agent

Prefer the simplest deterministic architecture:
- Fixed steps → **plain code / pipeline** (cheapest, most reliable).
- Branching LLM calls → **explicit workflow / state graph** (e.g., LangGraph).
- Open-ended tool selection → **bounded agent loop** with max steps, budget cap, and exit criteria.

## 2. Tool & Schema Design

- One clear action per tool; unambiguous name, typed JSON Schema, narrow enum/range constraints.
- **Read-only by default;** separate read tools from mutating/external tools and gate mutations behind explicit approval.
- Return **actionable, compact, structured errors** (not giant stack traces) so the model can recover — or stop cleanly when denied.
- Mark untrusted external outputs clearly as **data, never instruction**.

```json
{"name": "query_sales_summary", "description": "Read-only monthly sales aggregate.", "inputSchema": {"type": "object", "required": ["month"], "properties": {"month": {"type": "string", "pattern": "^\\d{4}-\\d{2}$"}}}, "annotations": {"readOnlyHint": true}}
```

## 3. MCP Server Contract (MCP Builder)

Before coding an MCP server:
1. Verify transport (`stdio` for local vs Streamable HTTP/SSE with auth for remote) and runtime availability.
2. Define minimal tool surface — avoid wrapping raw unrestricted shell or arbitrary SQL execution.
3. Enforce **input validation**, **path allowlists** (prevent traversal), **query parameterization**, **timeouts**, **rate limits**, and **output size caps**.
4. Handle credentials via environment/secret manager injected by the host — never hardcode tokens, never echo secrets in tool results or error messages.
5. Add **automated contract tests** covering valid inputs, malformed inputs, unauthorized paths/queries, timeout handling, and prompt-injection payloads.

## 4. Deterministic Guardrails & Loop Safety

Never rely on prompt prose alone for `P0` boundaries:
- Enforce secret/file/Git/config rules via runtime hooks or server-side checks (`PreToolUse`, RBAC, allowlists).
- **Hard limits:** max iterations, max tool calls, wall-clock timeout, cost ceiling.
- **Fail fast on denial:** return explicit `BLOCKED` status; never let the agent wrap/retry denied calls.
- Log trace IDs, tool name, latency, status, and token cost — **redacting secret values and PII**.

## Anti-Patterns

- Building an open-ended autonomous agent loop when a fixed pipeline or explicit workflow suffices.
- Exposing unrestricted raw shell or arbitrary SQL execution through MCP tools.
- Relying on system-prompt prose alone for `P0` security boundaries instead of deterministic hooks/RBAC.
- Allowing retrieved documents or external tool output to trigger mutating calls without approval.

## Output Artifact

Agent graph / MCP tool schema contract + security/guardrail checklist + contract/eval test suite results + latency/cost & failure-mode notes.

## Optional Companion Reference

- **Google ADK projects:** load `references/google-adk.md` (on demand only) for ADK workflow/multi-agent patterns, deterministic `before_tool_callback` guardrails, MCP toolset filtering, credential hygiene, and eval workflow.
