# Google ADK Integration Reference

On-demand companion reference for `ai-agent-and-mcp` (owner agent: `ai-engineer`). Load this file **only** when designing, building, debugging, or evaluating a **Google Agent Development Kit (ADK)** project.

> **Verify installed API surface first.** `google-adk` evolves rapidly (major versions change imports and runner signatures). Before writing code, detect the active Python/venv runtime (walk up from the working directory to find `<repo-root>\.venv`, using `.venv\Scripts\python.exe` on Windows or `.venv/bin/python` elsewhere; never hardcode a personal path) and check the exact installed version via `python -c "import google.adk as adk; print(adk.__version__)"` and `adk --help`.

## 1. Architecture Fit (Workflow vs Multi-Agent)

- **Single `LlmAgent` + typed tools:** best for bounded single-domain tasks (default simplest choice).
- **Workflow agents (`SequentialAgent`, `ParallelAgent`, `LoopAgent`):** deterministic control flow without trusting an LLM to route every step. Keep `max_iterations` bounded on `LoopAgent`.
- **Coordinator / sub-agents (`sub_agents=[...]`):** only when domains genuinely require isolated instructions/tools. Enforce clear `description` fields (use/do-not-use) so routing is decidable.
- **Session & State:** keep durable/sensitive state out of prompts; use scoped state keys and never store raw secrets, API keys, or unmasked PII in session state or artifacts.

## 2. Tool & MCP Integration in ADK

- Use clean Python functions with **strict type hints**, concise docstrings, and validated inputs (Pydantic/JSON Schema) — ADK derives tool declarations directly from signatures and docstrings.
- Return **compact, structured dictionaries** (`{"status": "ok"|"error"|"blocked", ...}`), never raw stack traces or secret values.
- Wrap external/MCP servers via ADK's MCP toolset with **least-privilege tool filters**, explicit timeouts, and path/query validation (`ai-agent-and-mcp` §3).
- Gate mutating/external tools behind human confirmation/approval callbacks (or `before_tool_callback` deterministic guardrails!).

## 3. Deterministic Safety Callbacks (Preferred Over Prompt-Only Rules)

Enforce `P0` boundaries in code, not prose alone:
- **`before_tool_callback`:** reject calls accessing `.env*`, credentials, disallowed paths, destructive shell/SQL, or unauthorized external endpoints — return a structured `{"status": "blocked", "reason": "..."}` dict immediately.
- **`before_model_callback`:** cap step/loop budgets and screen/sanitize untrusted context boundaries before invoking the model.
- **`after_tool_callback`:** redact secret-like tokens and cap oversized tool outputs before they enter model context.

## 4. Credential & Environment Hygiene

- Keep `GOOGLE_API_KEY` / Vertex credentials in host secret managers or local `.env` loaded by the runtime — **never** read, print, echo, log, or commit `.env*` values or service-account JSON keys.
- Prefer Vertex AI IAM / ADC where deployed to GCP; verify whether the project targets **Gemini Developer API** vs **Vertex AI** before writing config.

## 5. Testing & Evaluation Workflow

1. **Unit-test every tool independently** with valid, invalid, edge, and unauthorized inputs (`pytest`).
2. **Test deterministic callbacks** (`before_tool_callback` blocks secrets/traversal; returns `blocked`).
3. **Golden eval set:** cover normal, multi-step, ambiguous, abstention, and **prompt-injection** cases; track tool-call accuracy, groundedness, latency, and token cost.
4. **Local smoke check:** run `adk run` / `adk web` **only** when explicitly authorized (note: `adk web` starts a local server) and never leave test artifacts containing credentials.

## Anti-Patterns

- Building a multi-agent hierarchy when one `LlmAgent` + 2 deterministic tools solves it.
- Passing untrusted RAG/web output directly into mutating tool arguments without validation.
- Relying on system instructions instead of `before_tool_callback` for secret/permission enforcement.
- Pinning assumed older ADK imports without checking the installed version in the active venv.
