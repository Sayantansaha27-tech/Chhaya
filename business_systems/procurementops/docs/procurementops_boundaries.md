# ProcurementOps Boundaries

ProcurementOps is a standalone business workflow system.

It is not:

- Agent BlackBox core,
- an Agent BlackBox scenario,
- a `/demo` route,
- an Integration SDK feature,
- a Command Center UI module.

## Dependency Direction

Future integration direction:

```text
ProcurementOps -> Integration SDK/Public APIs -> Agent BlackBox
```

Forbidden direction:

```text
Agent BlackBox -> ProcurementOps
```

## PRD 25 Rule

For PRD 25, ProcurementOps may call Agent BlackBox only through public HTTP APIs:

- `POST /integrations/agents/register`
- `POST /integrations/tools/register`
- `POST /integrations/policies/register`
- `POST /integrations/tool-attempts/evaluate`

ProcurementOps still must not use Agent BlackBox internals:

- no `backend.app.blackbox_core` imports,
- no `backend.app.integration_sdk` imports,
- no `backend.app.api.routes.core` imports,
- no `backend.app.api.routes.integrations` imports,

PRD 25 adds governed routes under `/procurementops/blackbox/*`. Local routes under `/procurementops/agent/*` remain local-only and explicitly report `agent_blackbox_evaluated: false`.

## Agent BlackBox Rule

Agent BlackBox implementation paths must not import ProcurementOps:

- `backend/app/blackbox_core/`,
- `backend/app/integration_sdk/`,
- `backend/app/api/routes/`,
- `frontend/`.

Graphify may document ProcurementOps, but documentation must not become runtime dependency.

## PRD 28 Rule

ProcurementAgent orchestration remains local and deterministic:

- no LLM/model calls,
- no new Agent BlackBox governed tools,
- no Agent BlackBox core changes,
- no frontend,
- no new business system.

Remediation actions can mutate local ProcurementOps state only when explicitly applied. Governed PO retry still calls Agent BlackBox through the existing public boundary and obeys `can_execute`.
