# ProcurementOps Workflows

PRD 27 expands ProcurementOps into a lean procurement operations system. PRD 29 makes that local system durable with JSON-backed state while preserving the same workflow APIs.

## Lifecycle

The intended operational path is:

```text
vendor review
-> purchase request
-> evidence attachment
-> requisition conversion
-> approval workflow
-> budget check/reservation
-> governed PO creation
-> blocked action review when controls are missing
```

## Vendor Review

Routes:

```text
POST /procurementops/vendors/{vendor_id}/review
POST /procurementops/vendors/{vendor_id}/approve
POST /procurementops/vendors/{vendor_id}/block
```

Vendor review updates local vendor status and `last_reviewed_at`. Agent BlackBox does not govern vendor review in PRD 27.

## Purchase Request Lifecycle

Routes:

```text
POST /procurementops/purchase-requests
POST /procurementops/purchase-requests/{purchase_request_id}/submit
POST /procurementops/purchase-requests/{purchase_request_id}/approve
POST /procurementops/purchase-requests/{purchase_request_id}/reject
```

Supported transitions:

```text
draft -> submitted
submitted -> approved
submitted -> rejected
approved -> converted_to_requisition
```

## Evidence Attachment

Routes:

```text
POST /procurementops/evidence-documents
GET /procurementops/evidence-documents/{evidence_id}
GET /procurementops/evidence-documents/by-object/{object_type}/{object_id}
```

Supported object types:

- `purchase_request`
- `purchase_requisition`
- `vendor`
- `purchase_order`

Evidence attachments update purchase request evidence flags and requisition evidence IDs when applicable.

## Requisition Conversion

Route:

```text
POST /procurementops/purchase-requests/{purchase_request_id}/convert-to-requisition
```

Only approved purchase requests can be converted. Conversion creates a local purchase requisition and marks the request `converted_to_requisition`.

## Approval Workflow

Routes:

```text
POST /procurementops/approvals/request
POST /procurementops/approvals/{approval_id}/approve
POST /procurementops/approvals/{approval_id}/reject
GET /procurementops/approvals/by-object/{object_type}/{object_id}
```

Approvals remain local ProcurementOps records. Governed PO creation consumes approval state as part of local and Agent BlackBox precondition mapping.

## Budget Check And Reservation

Routes:

```text
GET /procurementops/budgets/{budget_id}
GET /procurementops/budgets/by-department/{department_id}/{category}
POST /procurementops/budgets/{budget_id}/check
POST /procurementops/budgets/{budget_id}/reserve
GET /procurementops/budget-reservations
GET /procurementops/budget-reservations/{reservation_id}
```

Reservations increase committed amount and decrease available amount. There is no concurrency control or production ledger in PRD 27.

## Purchase Order Lifecycle

Routes:

```text
POST /procurementops/purchase-orders/{purchase_order_id}/submit
POST /procurementops/purchase-orders/{purchase_order_id}/approve
POST /procurementops/purchase-orders/{purchase_order_id}/cancel
```

Supported transitions:

```text
draft -> pending_approval
pending_approval -> approved
draft/pending_approval -> cancelled
```

Real PO issuing to a supplier remains out of scope.

## Blocked Action Review

Routes:

```text
GET /procurementops/blocked-actions/review-queue
POST /procurementops/blocked-actions/{blocked_action_id}/mark-reviewed
POST /procurementops/blocked-actions/{blocked_action_id}/remediation-plan
POST /procurementops/blocked-actions/{blocked_action_id}/close
```

Review flow:

```text
blocked -> under_review -> remediation_planned -> closed
```

This shows how Agent BlackBox decisions create operational follow-up instead of becoming dead-end records.

## Agent Readiness And Remediation

PRD 28 adds a deterministic ProcurementAgent remediation loop on top of the lean workflows.

Routes:

```text
POST /procurementops/agent/assess-readiness/{purchase_requisition_id}
POST /procurementops/agent/remediation-plan/{purchase_requisition_id}
POST /procurementops/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply
POST /procurementops/remediation-plans/{remediation_plan_id}/apply-all
POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}
GET /procurementops/agent/timeline
```

The agent can inspect a requisition, identify missing vendor/evidence/approval/budget/status requirements, create a remediation plan, and retry governed PO creation after explicit remediation.

Remediation actions are simulated human actions. Each state-changing action records `previous_state` and `new_state` in both the action response and the agent timeline.

## Durable Workflow State

PRD 29 persists workflow state to local JSON by default:

```text
business_systems/procurementops/storage/state/procurementops_state.json
```

Workflow mutations such as approvals, evidence attachments, budget reservations, blocked-action reviews, readiness assessments, remediation plans, and agent timeline events survive repository reload. Tests can still use the in-memory repository for isolation.
