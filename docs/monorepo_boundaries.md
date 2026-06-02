# Monorepo Boundaries

Agent BlackBox currently lives inside the Chhaya repository. Future business systems can also live in this repo, but the code must remain extraction-ready.

## Target Shape

```text
Chhaya/
  backend/
    app/
      blackbox_core/
      integration_sdk/
      api/
      legacy/
  frontend/
  business_systems/
    refundops/
    procurementops/
  examples/
    curl/
    python/
    adapters/
    guardrails/
  docs/
  graphify/
```

PRD 22 created `business_systems/procurementops/` as a standalone read-only scaffold. PRD 23 adds local tools and ProcurementAgent behavior. PRD 25 connects governed ProcurementOps routes to Agent BlackBox through public HTTP APIs only.

PRD 24 adds generic external registry persistence inside Agent BlackBox. It does not integrate ProcurementOps or hardcode business-system-specific tools into core registries.

## Core Rule

Agent BlackBox core must not depend on business systems, scenarios, or legacy demos.

```text
Agents attempt actions.
Agent BlackBox evaluates and records.
Business systems execute or block based on the returned decision.
```

## Allowed Imports

- `integration_sdk -> blackbox_core` public models/runtime.
- `api -> blackbox_core` and `api -> integration_sdk`.
- `frontend -> public /core and /integrations APIs`.
- future `business_systems/* -> integration_sdk client/API/contracts`.

For PRD 25 specifically, `business_systems/procurementops/` uses HTTP public APIs rather than importing the Integration SDK. SDK import may be considered later, but direct core/API route imports remain forbidden.

For PRD 28, ProcurementAgent orchestration remains inside `business_systems/procurementops/` and must not add LLM calls, Agent BlackBox core imports, new governed tool registrations, or frontend dependencies.

For PRD 29, ProcurementOps owns local JSON state under `business_systems/procurementops/storage/state/`. Agent BlackBox must not read or write that storage, and ProcurementOps must not read or write Agent BlackBox storage directly.

For PRD 29.1, MongoDB is a shared infrastructure dependency but not a shared ownership boundary. Agent BlackBox owns `abb_*` collections. ProcurementOps owns `proc_*` collections. ProcurementOps builds `agent_memory_*` documents for MCP-ready memory, but Agent BlackBox still does not import ProcurementOps.

For PRD 30, the intelligence layer reads `agent_memory_*` and selected generic `abb_*` MongoDB collections, calls Gemini, and writes `agent_memory_intelligence_artifacts`. It must not import ProcurementOps business logic, call ProcurementOps mutation routes, or override Agent BlackBox decisions.

## Forbidden Imports

`backend.app.blackbox_core` must not import:

- `backend.app.agents`
- `backend.app.simulation`
- `backend.app.scenarios`
- `refund_agent`
- `refund_scenario`
- `business_systems`

`backend.app.integration_sdk` must not import:

- `backend.app.agents`
- `backend.app.simulation`
- `backend.app.scenarios.refundops`
- `refund_agent`
- `refund_scenario`

Future `business_systems/*` must not import Agent BlackBox internals directly. Use SDK/API/contracts instead.

PRD 25 ProcurementOps must not import:

- `backend.app.blackbox_core`
- `backend.app.integration_sdk`
- `backend.app.api.routes.core`
- `backend.app.api.routes.integrations`

ProcurementOps may call public paths such as `/integrations/tool-attempts/evaluate` over HTTP.

Agent BlackBox implementation paths must not hardcode standalone business-system identifiers.

Storage boundaries:

- `backend/app/*` must not reference `business_systems/procurementops/storage`.
- `business_systems/procurementops/*` must not reference `backend/storage/core` or `backend/storage/integrations`.
- `backend/app/*` must not directly write ProcurementOps `proc_*` MongoDB collections.
- `business_systems/procurementops/backend/app/*` must not directly write Agent BlackBox `abb_*` MongoDB collections.
- `backend/app/intelligence/*` must remain read-only with respect to business and governance execution state.
- `shared/mongodb/*` must not import `backend.app` or `business_systems` business logic.

Frontend code must not import backend internals. It should call public HTTP APIs only.

## Legacy Demo Boundary

The legacy refund demo can remain as historical proof-of-concept material, but it must not:

- define the product,
- become the primary UI path,
- become the core runtime acceptance gate,
- be imported by `blackbox_core`,
- be imported by `integration_sdk`.

## Boundary Validation

Run:

```bash
./venv/bin/python scripts/validate_boundaries.py
```

Expected output after PRD 22:

```text
Boundary validation passed.
```

If violations appear, remove the forbidden import. Do not work around the validator by hiding imports in helper modules.

## Future Business Systems

When business systems are added later:

1. Keep them outside `backend/app/blackbox_core`.
2. Normalize attempted actions into `GenericToolAttempt`.
3. Submit through `integration_sdk` or public `/integrations/*` APIs.
4. Fetch audit evidence through `/core/governance-packages/*`.
5. Keep external API execution outside Agent BlackBox.
