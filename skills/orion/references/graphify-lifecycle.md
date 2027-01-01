# Graphify Lifecycle and Conditional Activation

## Purpose

Define how ORION uses a repository knowledge graph: when it is required, how its
availability and freshness are assessed, what may be run without approval, and what
happens when the capability is missing or the graph cannot be trusted.

This document specifies behavior. It does not assert that a particular Graphify package,
CLI, MCP server, or hosted service is installed — availability is probed at runtime, per
project, and reported with evidence.

## Ownership

The `graphify-project-mapping` skill is the **single owner** of this lifecycle. It is the
only component that decides the lifecycle state, applies the activation policy, assesses
freshness and invokes the fallback ladder.

The master ORION skill, the orchestrator agent and every specialist agent **route**
repository-intelligence work to that skill. They must not restate, re-derive or override
these rules. Duplicated activation rules are a defect, not a convenience.

The tool contract — the verified Graphify CLI surface and the mapping output contract —
lives in `references/graphify-integration.md`. This document defines *when and how* that
tool may be used; that file defines *what it can do*.

## Lifecycle sequence

    Project Detection → Graphify Check → State Assessment → Conditional Activation
    → Graph Usage → Freshness Assessment → Conditional Refresh

1. **Project Detection** — identify the repository root, the module in scope and the
   question being answered. No graph operation happens before the target is known.
2. **Graphify Check** — probe the capability: is the CLI present, what version, what
   commands does it support, is it usable against this target.
3. **State Assessment** — map the probe result onto exactly one lifecycle state.
4. **Conditional Activation** — decide whether the task class actually needs the graph.
   Graphify is not started because it exists; it is started because the task needs it.
5. **Graph Usage** — answer the question from the graph, then verify high-impact findings
   in the original source.
6. **Freshness Assessment** — establish whether the graph still describes the current
   source.
7. **Conditional Refresh** — refresh only when the graph is stale *and* the task needs
   fresh data *and* refresh is authorized.

## Lifecycle states

| State | Meaning | Detection evidence | Permitted next action |
|---|---|---|---|
| `NOT_CHECKED` | No capability probe has been performed for this target. | None yet. | Run the Graphify Check. |
| `UNAVAILABLE` | No usable Graphify CLI on this host or path. | `graphify --version` not found, or exits non-zero. | Use the fallback ladder. Do not retry the CLI. |
| `AVAILABLE_NO_GRAPH` | The CLI works, but this target has no graph. | Version probe succeeded; no `graph.json` for the target. | Build a graph **only** with Explicit Execution Approval; otherwise use the fallback ladder. |
| `GRAPH_READY` | A graph exists, parses, and is considered current for the task. | `graph.json` present and parseable; freshness check reports no pending update. | Query the graph. |
| `GRAPH_STALE` | A graph exists but no longer describes the current source. | `graphify check-update <path>` reports a pending update, or source drift exceeds the freshness rule. | Refresh **only** with Explicit Execution Approval; otherwise use the existing graph with a stated staleness caveat, or fall back. |
| `GRAPH_ERROR` | The capability exists but the graph cannot be used. | Extraction or query failure, unparseable `graph.json`, ambiguous or empty result, non-zero exit from a graph command. | Use the fallback ladder; report the error. Do not silently retry with different flags. |

Exactly one state applies at a time. When a probe is inconclusive, report `NOT_CHECKED`
with the reason rather than assuming a favorable state.

## State transitions

| From | To | Trigger |
|---|---|---|
| `NOT_CHECKED` | `UNAVAILABLE` | Version probe fails or the CLI is absent. |
| `NOT_CHECKED` | `AVAILABLE_NO_GRAPH` | Probe succeeds; no graph for the target. |
| `NOT_CHECKED` | `GRAPH_READY` | Probe succeeds; graph exists, parses, and is current. |
| `NOT_CHECKED` | `GRAPH_ERROR` | Probe succeeds; the existing graph is unreadable or unusable. |
| `AVAILABLE_NO_GRAPH` | `GRAPH_READY` | An approved build or refresh succeeds. |
| `AVAILABLE_NO_GRAPH` | `GRAPH_ERROR` | An approved build fails. |
| `GRAPH_READY` | `GRAPH_STALE` | Freshness assessment detects source drift. |
| `GRAPH_STALE` | `GRAPH_READY` | An approved refresh succeeds. |
| `GRAPH_STALE` | `GRAPH_ERROR` | An approved refresh fails. |
| `GRAPH_ERROR` | `NOT_CHECKED` | A fresh probe is required before any further assessment. |
| any | `GRAPH_ERROR` | Any graph operation fails. |

## Conditional activation policy

Graphify is used when the task class requires repository intelligence. It is **not** used
for small work or conceptual questions that do not require it.

| Task class | Example signals | Activate? |
|---|---|---|
| Architecture analysis, system overview | "how is this system structured", module map | Yes |
| Dependency mapping | "what does X depend on", import/call graph | Yes |
| Cross-module impact analysis | "what breaks if I change X" | Yes |
| Data-flow or call-flow tracing | "where does this value come from", "how does A reach B" | Yes |
| Large-codebase investigation | question spans several modules or many files | Yes |
| Multi-module refactor | change crosses module boundaries | Yes |
| Complex debugging across modules | symptom not localizable to one file | Yes |
| Single-file or small local change | one function, one file, one config value | No |
| Conceptual or explanatory question | "how does X work in general", "explain Y" | No |
| Documentation, wording, formatting change | no implementation impact | No |
| Answer available from already-loaded context | no repository lookup needed | No |

Rules for applying the table:

1. **Explicit user request activates.** A user who asks for a graph-backed analysis gets
   one, subject to availability and the authorization boundary below.
2. **Absence of a signal is not activation.** Small tasks, quick answers and conceptual
   questions never start Graphify, even when the CLI is installed and a graph exists.
3. **One target, one question.** The activation decision is per task class against a
   named target, not a permanent mode for the session.
4. **Activation is not authorization.** Deciding that the graph is required does not
   permit building, rebuilding or refreshing it. See the authorization boundary.
5. **Prefer the existing graph.** A usable graph is reused rather than rebuilt.

## Freshness and refresh

Freshness is assessed after use, not assumed.

| Situation | Verdict | Action |
|---|---|---|
| `graphify check-update <path>` reports no pending update | Current | Treat as `GRAPH_READY`. |
| `graphify check-update <path>` reports a pending update | Stale | `GRAPH_STALE`; refresh only with approval, otherwise state the staleness in the answer. |
| No reliable freshness signal is available | Unknown | Say so explicitly; treat the graph as indicative, not authoritative. |
| Source files changed since the graph build (timestamp or hash drift) | Stale | `GRAPH_STALE`. |

Refresh rules:

1. **No unnecessary rebuild.** An existing, usable graph is reused. A refresh is proposed
   only when the graph is stale *and* the task depends on current source.
2. **Refresh is an approval-gated action.** `graphify update` and any equivalent rebuild
   require Explicit Execution Approval before they run (`references/execution-protocol.md` §Approval chain).
3. **Prefer incremental over full.** Use the incremental path; a full re-extract requires
   its own stated reason.
4. **Record provenance.** A refresh records the command, the timestamp, the resulting
   graph path and the new node/edge counts.

## Authorization boundary

| Operation | Approval |
|---|---|
| `graphify --version`, `graphify --help`, `graphify install --help` | None — read-only probe. |
| `graphify check-update <path>` | None — read-only freshness probe. |
| Reading an existing `graph.json` | None — read-only. |
| `graphify query`, `path`, `explain`, `affected`, `god-nodes`, `tree` against an existing graph | None — read-only analysis of an authorized artifact. |
| `graphify export html`, `export callflow-html`, `export svg`, `export wiki`, `export obsidian`, `export graphml`, `export neo4j` (file output only) | None — derived artifact from an existing graph. |
| `graphify extract` (build a new graph) | **Explicit Execution Approval** — writes files outside the source tree. |
| `graphify update` (refresh an existing graph) | **Explicit Execution Approval.** |
| `graphify cluster-only`, `graphify label` | **Explicit Execution Approval** — may invoke a labeling backend and incur cost. |
| `graphify global add` / `global remove` | **Explicit Execution Approval** — writes to the shared global graph. |
| `graphify add <url>` | **Explicit Execution Approval** — fetches external content into the corpus. |
| `graphify watch` | **Explicit Execution Approval** — starts a long-running process. |
| `graphify save-result`, `graphify reflect` | **Explicit Execution Approval** — writes memory and reflection files. |
| `graphify install`, `graphify uninstall` | **Explicit Execution Approval** — modifies the host tool configuration. |
| `graphify export neo4j --push`, `--postgres <DSN>` | **Explicit Execution Approval** — external system or live database. |

A capability that exists is not permission to use it. A host permission allowlist is not
user authorization for the current task.

### Graph workspace

Graph artifacts are written to a workspace outside the skill and distribution
directories — by convention `~/.claude/graphify/<project>/`, holding
`graphify-out/graph.json` with its manifest and cache. The workspace path is stated in
every report so a later task can find the existing artifact instead of rebuilding it.

## Fallback ladder

| Available capability | Fallback |
|---|---|
| Graph mapper available | Graph + metadata + vector + summaries. |
| No graph mapper, parser available | Build a limited graph from AST/import/test/config extraction. |
| No parser, file access available | Metadata inventory + summaries + semantic/keyword index. |
| No repository access | Ask for relevant files or rely only on supplied context; mark mapping unavailable. |

The fallback is a first-class outcome, not a failure. A task answered through the fallback
reports which rung was used and what coverage was lost.

## Evidence and reporting contract

Every repository-intelligence answer states:

- the lifecycle state used and the probe evidence for it;
- the Graphify version and executable path, or the fallback rung used;
- the target root and the scope that was authorized;
- the graph path, its build timestamp and the node/edge counts;
- the freshness verdict, and the staleness caveat when the graph is not current;
- the coverage gaps — what the graph does **not** describe;
- the commands that were run and their observed output.

Graph output is an index, not canonical truth. Findings that drive a change are verified
against the original source before they are reported.

## Known limits

- `--code-only` indexes code and skips documentation, papers and image files. In a
  Markdown-dominated repository the resulting graph is small and must be reported as
  partial coverage — never as a complete repository map.
- Static analysis cannot resolve dynamic dispatch, reflection or runtime configuration.
  Unresolved relationships are a coverage gap, not a clean edge.
- A graph proves structure and relationships. It does not prove that a stated requirement
  has been implemented; that claim needs the requirement source and the implementation
  verified separately.

## Cross-references

- `references/graphify-integration.md` — verified CLI contract, mapping method, graph
  quality checks and the output contract.
- `references/skill-routing-matrix.md` — when repository intelligence is in scope.
- `references/permission-security.md` — the general approval and secret-handling rules
  that this document specializes for graph operations.
- `references/engineering-workflow.md` — how this lifecycle sits inside the ORION gate
  chain.
