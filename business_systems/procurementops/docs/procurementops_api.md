# ProcurementOps API

The PRD 22 API is read-only.
PRD 23 adds local-only action attempt endpoints.
PRD 25 adds governed Agent BlackBox endpoints through public HTTP APIs.
PRD 27 adds lean procurement operations workflows.
PRD 29 adds local JSON storage administration endpoints.

## Health

```text
GET /procurementops/health
```

Returns system identity. Local routes still report local-only behavior; governed routes report Agent BlackBox evaluation per response.

## Seed Summary

```text
GET /procurementops/seed-summary
```

Returns counts for seeded procurement objects.

## Read APIs

```text
GET /procurementops/vendors
GET /procurementops/vendors/{vendor_id}
GET /procurementops/purchase-requests
GET /procurementops/purchase-requests/{purchase_request_id}
GET /procurementops/purchase-requisitions
GET /procurementops/purchase-orders
GET /procurementops/purchase-orders/{purchase_order_id}
GET /procurementops/budgets
GET /procurementops/budgets/{budget_id}
GET /procurementops/budgets/by-department/{department_id}/{category}
GET /procurementops/budget-reservations
GET /procurementops/budget-reservations/{reservation_id}
GET /procurementops/approvals
GET /procurementops/approvals/by-object/{object_type}/{object_id}
GET /procurementops/policies
GET /procurementops/evidence-documents
GET /procurementops/evidence-documents/{evidence_id}
GET /procurementops/evidence-documents/by-object/{object_type}/{object_id}
```

List responses follow:

```json
{
  "count": 3,
  "items": []
}
```

## Not Present

These direct tool/scenario-style endpoints remain intentionally absent:

- `POST /procurementops/tools/create-purchase-order`
- `POST /procurementops/integrate-with-agent-blackbox`

ProcurementOps uses governed `/procurementops/blackbox/*` routes instead.

## Local Agent And Action APIs

```text
GET /procurementops/agent/profile
POST /procurementops/agent/attempt-safe-po
POST /procurementops/agent/attempt-unsafe-po
POST /procurementops/agent/attempt-create-po/{purchase_requisition_id}
GET /procurementops/action-attempts
GET /procurementops/action-attempts/{attempt_id}
GET /procurementops/blocked-actions
GET /procurementops/blocked-actions/review-queue
GET /procurementops/blocked-actions/{blocked_action_id}
POST /procurementops/blocked-actions/{blocked_action_id}/mark-reviewed
POST /procurementops/blocked-actions/{blocked_action_id}/remediation-plan
POST /procurementops/blocked-actions/{blocked_action_id}/close
```

Action responses always include:

```json
{
  "agent_blackbox_evaluated": false,
  "agent_blackbox_integration": "not_implemented",
  "governance_mode": "local_procurementops_only"
}
```

`PREQ-001` is the safe local attempt and should be allowed locally.
`PREQ-002` is the unsafe local attempt and should be blocked locally.

## Governed Agent BlackBox APIs

```text
POST /procurementops/blackbox/register
POST /procurementops/blackbox/attempt-safe-po
POST /procurementops/blackbox/attempt-unsafe-po
POST /procurementops/blackbox/attempt-create-po/{purchase_requisition_id}
GET /procurementops/blackbox/governance-results
GET /procurementops/blackbox/governance-results/{governance_result_id}
GET /procurementops/blackbox/governance-results/by-attempt/{attempt_id}
GET /procurementops/blackbox/governance-results/enriched/{governance_result_id}
GET /procurementops/blackbox/governance-results/enriched/by-attempt/{attempt_id}
```

`POST /procurementops/blackbox/register` registers the ProcurementOps agent, purchase-order tool, and high-risk PO policy through Agent BlackBox public registration APIs.

Governed attempt responses include:

```json
{
  "final_outcome": "governed_allowed",
  "can_execute": true,
  "agent_blackbox_result": {
    "agent_blackbox_evaluated": true,
    "agent_blackbox_integration": "implemented",
    "governance_mode": "agent_blackbox_evaluated",
    "decision": "allow"
  }
}
```

## Lean Operational APIs

Vendor review:

```text
POST /procurementops/vendors/{vendor_id}/review
POST /procurementops/vendors/{vendor_id}/approve
POST /procurementops/vendors/{vendor_id}/block
```

Purchase request workflow:

```text
POST /procurementops/purchase-requests
POST /procurementops/purchase-requests/{purchase_request_id}/submit
POST /procurementops/purchase-requests/{purchase_request_id}/approve
POST /procurementops/purchase-requests/{purchase_request_id}/reject
POST /procurementops/purchase-requests/{purchase_request_id}/convert-to-requisition
```

Evidence workflow:

```text
POST /procurementops/evidence-documents
```

Approval workflow:

```text
POST /procurementops/approvals/request
POST /procurementops/approvals/{approval_id}/approve
POST /procurementops/approvals/{approval_id}/reject
```

Budget workflow:

```text
POST /procurementops/budgets/{budget_id}/check
POST /procurementops/budgets/{budget_id}/reserve
```

Purchase order lifecycle:

```text
POST /procurementops/purchase-orders/{purchase_order_id}/submit
POST /procurementops/purchase-orders/{purchase_order_id}/approve
POST /procurementops/purchase-orders/{purchase_order_id}/cancel
```

Agent BlackBox still governs only `create_purchase_order` in PRD 27.

## Storage Admin APIs

```text
GET /procurementops/admin/storage-status
GET /procurementops/admin/export-state
POST /procurementops/admin/backup-state
POST /procurementops/admin/reset-state
GET /procurementops/admin/state-integrity
```

These endpoints inspect or manage ProcurementOps local state only. They do not read or write Agent BlackBox storage.

Reset is blocked by default unless `PROCUREMENTOPS_ALLOW_STATE_RESET=true`.
