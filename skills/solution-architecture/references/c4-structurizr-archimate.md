# C4 Model, Structurizr DSL & ArchiMate Traceability

On-demand reference for `solution-architecture`. Applies industry-standard C4, Structurizr DSL, and ArchiMate enterprise modeling notations cleanly inside ORION. Load only when modeling multi-container/enterprise architecture or preparing architecture-as-code diagrams.

## 1. C4 Model — Right-Sized Zoom Levels

Stop at the lowest level that actually answers the decision question:

| Level | Shows | Audience | When to use |
|---|---|---|---|
| **L1 System Context** | Target system, users/personas, external systems, high-level protocols | Execs, stakeholders, architects | Almost every non-trivial design |
| **L2 Container** | Deployable/runnable units (API, worker, web app, DB, queue, vector store, bucket) + tech & protocols | Architects, engineers, platform, security | Core handoff artifact for specialist roles |
| **L3 Component** | Logical modules inside one container + interfaces | Implementing engineers (`software-engineer`, `ai-engineer`) | Only for complex or high-risk containers |
| **L4 Code** | Classes/ERD/sequence detail | Implementers | Rarely — prefer actual code, `graphify-project-mapping`, or typed ERD/sequence diagrams |

*Honesty rule:* Mark every element `VERIFIED`, `INFERRED`, `UNKNOWN`, `REQUIRES CONFIRMATION`, or `NOT PROVISIONED`.

## 2. Minimal Structurizr DSL Template

Keep IDs ASCII snake/camel-case and never include secrets or real internal credentials in descriptions.

```dsl
workspace "<System Name>" "<Short scope description>" {
  model {
    user = person "Primary User" "<Role/goal>"
    extSystem = softwareSystem "External System" "<Dependency>" "External"

    target = softwareSystem "<Target System>" "<Core purpose>" {
      ui = container "Web Client" "<Purpose>" "<Tech>"
      api = container "Core API" "<Purpose>" "<Tech>"
      db = container "Primary Store" "<Data held>" "<Tech>" "Database"
      worker = container "Async Worker" "<Background jobs>" "<Tech>"
    }

    user -> ui "Uses" "HTTPS"
    ui -> api "Calls" "JSON/HTTPS"
    api -> db "Reads/Writes" "<Protocol>"
    api -> worker "Enqueues jobs" "<Queue/Protocol>"
    worker -> extSystem "Integrates" "HTTPS"
  }

  views {
    systemContext target "Context" {
      include *
      autoLayout
    }
    container target "Containers" {
      include *
      autoLayout
    }
  }
}
```

## 3. ArchiMate 3-Layer Traceability (Enterprise Scope Only)

Use when stakeholder decisions must trace **why** (business capability) through **what** (application) to **where** (technology/infra):

| ArchiMate Layer | Key Concepts | ORION Owner / Source |
|---|---|---|
| **Strategy / Business** | Capabilities, Value Streams, Actors, Business Processes, Goals | `business-analyst` (BRD/PRD/RTM, KPI tree) |
| **Application** | Application Components, Services, Interfaces, Data Objects | `solution-architect` + `software-engineer` / `data-engineer` / `ai-engineer` |
| **Technology / Physical** | Nodes, Devices, System Software, Artifacts, Networks, Security Zones | `solution-architect` + `platform-engineer` + `security-review` |

Minimum traceability table when full ArchiMate tooling is unavailable:

```markdown
| Business Capability / Goal | Application Container (C4 L2) | Key Data Object & Classification | Technology / Hosting | Linked ADR / Risk |
|---|---|---|---|---|
| ... | ... | ... | ... (`NOT PROVISIONED` if planned) | `ADR-001` |
```

## 4. Bridge to ORION `architecture-diagrams` (No Overlap)

Do **not** build a second HTML/SVG diagram renderer. Map C4, deployment, integration, data flow, and trust-boundary views directly into `architecture-diagrams` typed JSON IR:

- `layers`: e.g. `["Client", "Edge / Trust Boundary", "Application", "Async / AI", "Data & Storage", "External"]`
- `nodes[].kind`: match component role (`client`, `service`, `store`, `source`, `model`, `agent`, `gate`, `external`, `entity`, `state`)
- `nodes[].meta`: concise protocol/tech + status tag (`VERIFIED` / `INFERRED` / `UNKNOWN` / `REQUIRES CONFIRMATION` / `NOT PROVISIONED`)
- `diagram_type`: `c4_context`, `c4_container`, `c4_component`, `deployment`, `integration`, `data_flow`, `trust_boundary`, `architecture`, `etl_flow`, `rag_agent_flow`, `erd`, `sequence`, or `state`
- Validate offline with `python -B skills/architecture-diagrams/scripts/render_diagram.py <input.json> --validate-only` before rendering HTML/SVG.
