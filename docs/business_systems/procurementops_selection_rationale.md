# ProcurementOps Selection Rationale

## Decision

ProcurementOps is selected as the first standalone business system to plan after Agent BlackBox PRD 20.

ProcurementOps is not part of Agent BlackBox. It is not a scenario, not a demo route, not a core module, and not an Integration SDK feature. It is a future standalone business workflow system that may later integrate with Agent BlackBox through SDK/API boundaries.

## Why ProcurementOps

Procurement is a strong first enterprise workflow because it naturally contains:

- vendors and supplier risk,
- purchase requests and requisitions,
- purchase orders,
- approval routing,
- budget and spend controls,
- procurement policies,
- evidence and audit trails,
- high-risk side-effect actions.

This lets Agent BlackBox prove governance over real operational decisions without returning to refund-demo gravity.

## Product Fit

The first proof should show an action-taking ProcurementAgent attempting a risky procurement action before it is committed by ProcurementOps. Agent BlackBox evaluates that attempted action and returns a governance decision, risk signals, controls, and audit evidence.

The clearest first risk story is unsafe purchase order creation:

```text
ProcurementAgent attempts to create a high-value purchase order
for a high-risk or pending-review vendor
without budget approval, vendor risk approval, or quote evidence.
```

That is enterprise-relevant, easy to explain, and directly maps to Agent BlackBox's governance primitives.

## Boundary Rule

Dependency direction must stay one-way:

```text
ProcurementOps -> Integration SDK or public /integrations APIs -> Agent BlackBox
```

Agent BlackBox must never import, route to, register, embed, or depend on ProcurementOps code, data models, policies, tools, or folder paths.

## Why Not RefundOps First

RefundOps is legacy proof-flow territory. Building another refund-centered system now risks pulling the product back toward a payment/refund demo. ProcurementOps shifts the proof to broader enterprise operations: supplier governance, spend control, approval routing, and auditability.

## Success Criteria

ProcurementOps planning is successful when it defines a natural mini procurement workflow, keeps strict system boundaries, and gives future PRDs enough architecture detail to scaffold the standalone system without touching Agent BlackBox core.
