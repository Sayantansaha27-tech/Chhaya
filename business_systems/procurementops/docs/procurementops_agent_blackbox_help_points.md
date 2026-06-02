# ProcurementOps Agent BlackBox Help Points

PRD 27 keeps Agent BlackBox governance focused and explicit.

## Governed Now

Agent BlackBox governs:

```text
create_purchase_order
```

This remains the highest-value proof point because it is an external spend commitment. ProcurementOps registers the agent, tool, and policy through public Agent BlackBox APIs, then submits GuardrailEvaluationRequest payloads for governed PO attempts.

## Local In PRD 27

The following workflows are local ProcurementOps capabilities:

- vendor review,
- purchase request lifecycle,
- evidence attachment,
- requisition conversion,
- approval decisions,
- budget reservation,
- purchase order lifecycle after draft creation,
- blocked action review.

These workflows provide realistic procurement context for governed PO creation.

## Agent Help In PRD 28

ProcurementAgent now helps before and after a governed block by:

- assessing requisition readiness,
- identifying missing requirements,
- creating remediation plans,
- applying explicit simulated remediation actions,
- recording audited previous/new state for every mutation,
- retrying governed PO creation after remediation.

This does not add new Agent BlackBox governed tools. The final risky action is still `create_purchase_order`.

## Future Governance Candidates

Future phases can register and govern:

- `approve_high_risk_vendor`
- `override_budget_check`
- `issue_purchase_order`
- `approve_rejected_requisition`

Each candidate should be added through external registration, not Agent BlackBox seed registries.

## Boundary

Allowed:

```text
ProcurementOps -> Public Agent BlackBox APIs -> Agent BlackBox
```

Forbidden:

- Agent BlackBox importing ProcurementOps.
- ProcurementOps importing Agent BlackBox core.
- ProcurementOps importing Agent BlackBox API route internals.
- ProcurementOps adding procurement definitions to Agent BlackBox default registry seeds.
