# ProcurementOps Agent BlackBox Integration

PRD 25 connects ProcurementOps to Agent BlackBox through public HTTP integration APIs.

ProcurementOps remains a standalone business system. Agent BlackBox does not import ProcurementOps, and no procurement definitions are added to Agent BlackBox default seed registries.

## Boundary

```text
ProcurementOps -> /integrations/* public APIs -> Agent BlackBox
```

Forbidden:

- ProcurementOps importing `backend.app.blackbox_core`
- ProcurementOps importing Agent BlackBox API route internals
- Agent BlackBox importing `business_systems.procurementops`
- Agent BlackBox hardcoding `procurement_agent`, `create_purchase_order`, or procurement policies

## Public APIs Used

ProcurementOps uses:

- `POST /integrations/agents/register`
- `POST /integrations/tools/register`
- `POST /integrations/policies/register`
- `POST /integrations/tool-attempts/evaluate`

It does not call `/core/*` for execution decisions.

## Runtime Behavior

Governed routes:

1. Build or record a local ProcurementOps action attempt without committing a PO.
2. Map the local attempt into a public GuardrailEvaluationRequest payload.
3. Submit that payload to Agent BlackBox.
4. Store Agent BlackBox governance metadata locally.
5. Follow `can_execute`.

If Agent BlackBox is unavailable or returns an invalid response, ProcurementOps fails closed.

PRD 29 stores local governance results in the ProcurementOps local JSON state file. Agent BlackBox audit packages remain in Agent BlackBox storage; ProcurementOps stores only the returned metadata and URLs.

## PRD 27 Governance Scope

PRD 27 expands ProcurementOps workflows, but it does not add new governed tools.

Agent BlackBox continues to govern:

```text
create_purchase_order
```

Vendor review, approval decisions, budget reservation, evidence attachment, and blocked-action review are local ProcurementOps workflows in this phase. They provide richer procurement context for PO governance and prepare future governance candidates such as high-risk vendor approval, budget override, and PO issuing.

## PRD 26 E2E Harness

The PRD 26 harness validates the integrated flow through the same public HTTP boundary:

```bash
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e
```

The harness verifies:

- unknown tools still return `block_or_require_registration`,
- registration makes `create_purchase_order` known through the external registry,
- local routes still return `agent_blackbox_evaluated: false`,
- governed safe attempts return `governed_allowed`,
- governed unsafe attempts return `governed_blocked`,
- governance result storage is queryable,
- returned package and evidence summary URLs are retrievable,
- boundary validation still passes.

This is a reliability harness. It does not add demo-only behavior, frontend UI, production database persistence, auth, deployment, or real ERP/procurement connectivity.
