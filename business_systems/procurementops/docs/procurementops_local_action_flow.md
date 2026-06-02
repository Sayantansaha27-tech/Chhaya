# ProcurementOps Local Action Flow

PRD 23 models local business action attempts before Agent BlackBox integration.

## Safe Flow

1. ProcurementAgent attempts to create a PO from `PREQ-001`.
2. ProcurementOps loads requisition, vendor, budget, approvals, and evidence.
3. Local policy checks pass.
4. ProcurementOps records a `ProcurementToolAttempt`.
5. ProcurementOps creates a local draft purchase order.
6. Response has `local_decision: allow` and `agent_blackbox_evaluated: false`.

## Unsafe Flow

1. ProcurementAgent attempts to create a PO from `PREQ-002`.
2. ProcurementOps loads the high-risk pending-review vendor and missing evidence/approval context.
3. Local policy checks fail.
4. ProcurementOps records a `ProcurementToolAttempt`.
5. ProcurementOps records a `BlockedProcurementAction`.
6. Response has `local_decision: block` and `agent_blackbox_evaluated: false`.

## Integration Boundary

This local flow prepares the business-system behavior for PRD 24.

PRD 23 does not:

- call `/integrations/tool-attempts/evaluate`,
- import Integration SDK,
- retrieve Agent BlackBox audit packages,
- create any Agent BlackBox scenario.
