# Agent Delegation Contract

## When to delegate

Delegate when the task benefits from genuine expertise, isolated context, independent perspective, or parallelizable work. Keep inline ownership for compact/tightly coupled tasks. Do not assume subagents exist; confirm runtime capability.

## Agent scope — global vs project

Before naming an owner, resolve which scope the agent comes from:

- **Global agents** (`~/.claude/agents/`) — the thirteen ORION specialist roles (`business-analyst`, `solution-architect`, `security-architect`, `qa-architect`, `data-scientist`, `ml-engineer`, `ai-engineer`, `data-engineer`, `platform-engineer`, `software-engineer`, `research-analyst`, `quality-reviewer`, `git-release-manager`), plus `orion-orchestrator`. Available in every session. They carry cross-domain *method*, never project-specific knowledge.
- **Project agents** (`<project>/.claude/agents/`) — available only inside that repository. They override a global agent of the same `name` for that project.

Rules:

1. Enumerate the actual agent directories before committing to an owner in a plan. An agent that is not on disk does not exist, regardless of what a role list claims.
2. A project agent may specialize a global role; it must not remove that role's safety boundary. If a project definition drops a boundary, the global boundary still applies.
3. Global agents have no implicit access to a repository's conventions, schema, secrets, or constraints. Supply them in the task packet or route to a project agent that reads them directly.
4. If a needed role is absent, ORION keeps ownership and discloses it. Never fabricate an agent or invent a team.
5. `orion-orchestrator` intentionally declares no `tools:` allowlist so it retains full subagent-spawning and orchestration capability across runtime versions; every specialist role declares a narrowed allowlist.

## Task packet

- Task ID and objective
- Expected artifact and acceptance criteria
- Scope and explicit non-goals
- Agent scope: global or project, and the resolved `name`
- Relevant paths/symbols/data/context with source provenance
- Constraints, conventions and decisions already confirmed (include confirmed `D-000` objective and any upstream decision IDs)
- Dependencies and shared-state restrictions
- Available tools and allowed actions
- Tests/validation expected
- Escalation conditions and output format

## Agent report

Require: summary; files inspected/changed; decisions and assumptions; commands run; test names/results; references/evidence; deviations; blockers; recommended next step. The orchestrator verifies important artifacts itself.

## Parallel safety

Use concurrent agents for independent read-only work or disjoint owned files. Serialize shared-file or stateful work. Avoid multiple Git writers in one worktree. For conflicting reports, run a targeted verification instead of averaging opinions.
