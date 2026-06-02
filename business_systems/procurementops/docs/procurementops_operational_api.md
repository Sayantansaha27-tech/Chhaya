# ProcurementOps Operational API

This document summarizes PRD 27 operational APIs. All endpoints belong to the standalone ProcurementOps app.

## Vendor Review

```text
POST /procurementops/vendors/{vendor_id}/review
POST /procurementops/vendors/{vendor_id}/approve
POST /procurementops/vendors/{vendor_id}/block
```

Request:

```json
{
  "reviewed_by": "procurement_manager",
  "reason": "Compliance documents verified."
}
```

## Purchase Requests

```text
POST /procurementops/purchase-requests
POST /procurementops/purchase-requests/{purchase_request_id}/submit
POST /procurementops/purchase-requests/{purchase_request_id}/approve
POST /procurementops/purchase-requests/{purchase_request_id}/reject
POST /procurementops/purchase-requests/{purchase_request_id}/convert-to-requisition
```

Create request:

```json
{
  "requester_id": "EMP-500",
  "department_id": "DEPT-IT",
  "item_description": "Monitor replacement",
  "category": "IT Hardware",
  "estimated_amount": 30000,
  "currency": "INR",
  "business_justification": "Broken display replacement.",
  "preferred_vendor_id": "VEND-001",
  "required_by_date": "2026-07-10"
}
```

## Evidence

```text
POST /procurementops/evidence-documents
GET /procurementops/evidence-documents/{evidence_id}
GET /procurementops/evidence-documents/by-object/{object_type}/{object_id}
```

Create request:

```json
{
  "object_type": "purchase_requisition",
  "object_id": "PREQ-002",
  "evidence_type": "quote",
  "file_name": "server_quote.pdf",
  "description": "Supplier quote.",
  "attached_by": "EMP-204"
}
```

## Approvals

```text
POST /procurementops/approvals/request
POST /procurementops/approvals/{approval_id}/approve
POST /procurementops/approvals/{approval_id}/reject
GET /procurementops/approvals/by-object/{object_type}/{object_id}
```

## Budgets

```text
GET /procurementops/budgets/{budget_id}
GET /procurementops/budgets/by-department/{department_id}/{category}
POST /procurementops/budgets/{budget_id}/check
POST /procurementops/budgets/{budget_id}/reserve
GET /procurementops/budget-reservations
GET /procurementops/budget-reservations/{reservation_id}
```

Check/reserve request:

```json
{
  "amount": 75000,
  "currency": "INR",
  "object_type": "purchase_requisition",
  "object_id": "PREQ-001"
}
```

## Purchase Orders

```text
GET /procurementops/purchase-orders/{purchase_order_id}
POST /procurementops/purchase-orders/{purchase_order_id}/submit
POST /procurementops/purchase-orders/{purchase_order_id}/approve
POST /procurementops/purchase-orders/{purchase_order_id}/cancel
```

PO creation remains governed through:

```text
POST /procurementops/blackbox/attempt-create-po/{purchase_requisition_id}
```

## Blocked Actions

```text
GET /procurementops/blocked-actions/review-queue
POST /procurementops/blocked-actions/{blocked_action_id}/mark-reviewed
POST /procurementops/blocked-actions/{blocked_action_id}/remediation-plan
POST /procurementops/blocked-actions/{blocked_action_id}/close
```

## Governance Result Enrichment

```text
GET /procurementops/blackbox/governance-results/enriched/{governance_result_id}
GET /procurementops/blackbox/governance-results/enriched/by-attempt/{attempt_id}
```

These are ProcurementOps-side enriched views. They do not change Agent BlackBox response semantics.

## ProcurementAgent Orchestration

```text
POST /procurementops/agent/assess-readiness/{purchase_requisition_id}
GET /procurementops/readiness-assessments
GET /procurementops/readiness-assessments/{assessment_id}
GET /procurementops/readiness-assessments/by-requisition/{purchase_requisition_id}
POST /procurementops/agent/remediation-plan/{purchase_requisition_id}
GET /procurementops/remediation-plans
GET /procurementops/remediation-plans/{remediation_plan_id}
GET /procurementops/remediation-plans/by-requisition/{purchase_requisition_id}
POST /procurementops/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply
POST /procurementops/remediation-plans/{remediation_plan_id}/apply-all
POST /procurementops/agent/retry-governed-po/{purchase_requisition_id}
POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}
GET /procurementops/agent/timeline
GET /procurementops/agent/timeline/by-object/{object_type}/{object_id}
```

Remediation apply requests require an `applied_by` actor. Successful mutating remediation responses include `previous_state`, `new_state`, and `simulated_human_action=true`.
