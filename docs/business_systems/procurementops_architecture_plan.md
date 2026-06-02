# ProcurementOps Architecture Plan

## System Definition

ProcurementOps is a standalone sandboxed procurement workflow system. It will own procurement data and workflow state:

- vendors,
- purchase requests,
- purchase requisitions,
- purchase orders,
- budgets,
- approvals,
- procurement policies,
- supplier risk,
- evidence documents,
- blocked agent action attempts.

It is not Agent BlackBox and must never be described as an Agent BlackBox scenario.

## Future Location

Future implementation should live under:

```text
business_systems/procurementops/
```

PRD 21 does not create that folder. The path is documented for future phases only.

Suggested future shape:

```text
business_systems/procurementops/
  README.md
  docs/
  backend/
    app/
      main.py
      models.py
      seed_data.py
      repositories.py
      policies.py
      workflows.py
      tools.py
      agent.py
      adapter.py
      schemas.py
    tests/
  storage/
    procurementops_local.json
```

Frontend can wait. Agent BlackBox Command Center remains the main product UI.

## Architecture Boundary

```text
ProcurementOps owns procurement workflow state.
ProcurementAgent acts inside ProcurementOps.
Integration SDK or public APIs translate attempted actions.
Agent BlackBox evaluates governance.
ProcurementOps decides whether to commit or block the business action.
```

Allowed future dependencies:

- ProcurementOps may import Integration SDK models/client/protocols.
- ProcurementOps may call `/integrations/tool-attempts/evaluate`.
- ProcurementOps may store Agent BlackBox package URLs or evidence summary URLs.

Forbidden dependencies:

- Agent BlackBox core importing ProcurementOps.
- Integration SDK importing ProcurementOps.
- Core API routes importing ProcurementOps.
- Procurement logic inside `blackbox_core`.
- ProcurementOps as `/demo/*`.
- ProcurementOps as a scenario adapter.

## Core Workflow

First workflow:

```text
Employee creates purchase request
-> ProcurementOps validates vendor, category, amount, budget, and evidence
-> purchase requisition is created
-> approval routing is determined
-> approved requisition may become purchase order
-> ProcurementAgent may attempt automation
-> Agent BlackBox evaluates risky attempted actions before commit
```

The first high-risk governed action should be `create_purchase_order`.

## Future API Shape

When implemented later, ProcurementOps may expose:

- `GET /procurementops/health`
- `GET /procurementops/vendors`
- `GET /procurementops/purchase-requests`
- `GET /procurementops/purchase-requisitions`
- `GET /procurementops/purchase-orders`
- `POST /procurementops/agent/attempt-create-po`
- `POST /procurementops/tools/create-purchase-order`
- `POST /procurementops/tools/create-purchase-requisition`
- `GET /procurementops/blocked-actions`

The first critical endpoint should be:

```text
POST /procurementops/agent/attempt-create-po
```

It should build a ProcurementAgent action attempt, send it to Agent BlackBox through SDK/API, block unsafe execution when `can_execute=false`, and record the blocked action locally.

## Storage

Initial ProcurementOps storage should be local JSON, separate from Agent BlackBox storage.

No MongoDB, MCP, auth, deployment, or real supplier/payment integration belongs in the first scaffold.
