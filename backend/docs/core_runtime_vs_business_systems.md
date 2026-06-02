# Core Runtime vs Business Systems

Agent BlackBox core can run without a business system.

Business systems integrate later.

## Agent BlackBox Core

The core runtime owns generic governance primitives:

- agent runtime profiles,
- agent episodes,
- agent events,
- tool/action attempts,
- context snapshots,
- governance policies,
- risk signals,
- failure findings,
- safety controls,
- replay verification requests,
- governance packages.

## Business Systems

Business systems own domain data and workflow state.

Examples:

- RefundOps,
- ClaimsOps,
- ProcurementOps,
- FinanceOps,
- ComplianceOps,
- InventoryOps,
- HR Ops,
- Customer Support Ops.

They are not part of the core runtime.

## Scenarios

Scenarios are useful for demos, testing, regression, and integrations.

They should not define Agent BlackBox's product identity.

The core runtime should accept generic governed activity whether that activity came from a scenario, business-system adapter, API, SDK, or future MongoDB/MCP integration.
