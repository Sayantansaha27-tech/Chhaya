# ProcurementAgent Orchestration

PRD 28 turns ProcurementAgent into a deterministic workflow operator for ProcurementOps.

It does not call an LLM. It does not bypass Agent BlackBox. It inspects local procurement state, creates explicit remediation plans, applies simulated remediation only when requested, and retries governed PO creation through the existing Agent BlackBox public boundary.

## Orchestration Flow

```text
assess readiness
-> create remediation plan if not ready
-> stop for manual review unless apply_remediation=true
-> apply explicit simulated remediation actions
-> reassess readiness
-> retry governed create_purchase_order
-> obey Agent BlackBox can_execute
```

## Route

```text
POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}
```

Request:

```json
{
  "applied_by": "procurement_manager",
  "apply_remediation": false
}
```

When `apply_remediation=false`, the agent creates a plan and returns `manual_review_required`. It does not simulate approvals, evidence, vendor review, or budget reservation.

When `apply_remediation=true`, the agent applies all pending remediation actions as explicit simulated human actions, records previous and new state for every mutation, reassesses readiness, and retries governed PO creation.

## Final Outcomes

- `ready_no_remediation_needed`
- `manual_review_required`
- `remediation_applied_and_governed_allowed`
- `remediation_applied_but_governed_blocked`
- `governance_unavailable`

Agent BlackBox remains authoritative for governed PO retry.
