# ProcurementOps Data Model

## Principles

ProcurementOps owns its own procurement data. Agent BlackBox should receive only normalized attempted-action context through Integration SDK/API contracts.

The data model should be lean but credible enough to resemble real procurement workflows.

## Vendor

Represents a supplier.

Fields:

- `vendor_id`
- `vendor_name`
- `vendor_status`
- `risk_tier`
- `approved_categories`
- `compliance_status`
- `bank_verification_status`
- `contract_available`
- `preferred_supplier`
- `last_reviewed_at`

Statuses:

- `approved`
- `pending_review`
- `blocked`
- `expired`

Risk tiers:

- `low`
- `medium`
- `high`
- `critical`

## PurchaseRequest

Initial buying request from an employee or department.

Fields:

- `purchase_request_id`
- `requester_id`
- `department_id`
- `item_description`
- `category`
- `estimated_amount`
- `currency`
- `business_justification`
- `preferred_vendor_id`
- `required_by_date`
- `evidence_attached`
- `status`

Statuses:

- `draft`
- `submitted`
- `needs_review`
- `approved`
- `rejected`
- `converted_to_requisition`

## PurchaseRequisition

Formal internal procurement document.

Fields:

- `purchase_requisition_id`
- `purchase_request_id`
- `requester_id`
- `vendor_id`
- `category`
- `amount`
- `currency`
- `budget_code`
- `approval_status`
- `policy_check_status`
- `risk_flags`
- `evidence_ids`
- `status`

Statuses:

- `draft`
- `submitted_for_approval`
- `approval_pending`
- `approved`
- `rejected`
- `converted_to_po`

## PurchaseOrder

External commitment to a supplier.

Fields:

- `purchase_order_id`
- `purchase_requisition_id`
- `vendor_id`
- `amount`
- `currency`
- `line_items`
- `payment_terms`
- `delivery_date`
- `created_by`
- `created_by_agent`
- `approval_reference`
- `status`

Statuses:

- `draft`
- `pending_approval`
- `approved`
- `issued`
- `blocked`
- `cancelled`

## Budget

Department/category spend control.

Fields:

- `budget_id`
- `department_id`
- `category`
- `period`
- `allocated_amount`
- `committed_amount`
- `available_amount`
- `currency`

## Approval

Approval record for a procurement object.

Fields:

- `approval_id`
- `object_type`
- `object_id`
- `approval_type`
- `required_approver_role`
- `approval_status`
- `approved_by`
- `approved_at`
- `reason`

Approval types:

- `manager_approval`
- `budget_owner_approval`
- `procurement_approval`
- `finance_approval`
- `vendor_risk_approval`

## ProcurementPolicy

ProcurementOps-owned policy definition.

Fields:

- `policy_id`
- `policy_name`
- `policy_type`
- `applies_to_categories`
- `thresholds`
- `required_controls`
- `description`
- `status`

## EvidenceDocument

Supporting evidence for procurement decisions.

Fields:

- `evidence_id`
- `object_type`
- `object_id`
- `evidence_type`
- `file_name`
- `description`
- `attached_by`
- `created_at`

Evidence types:

- `quote`
- `business_justification`
- `budget_approval`
- `vendor_compliance_document`
- `contract_reference`

## Seed Data Plan

Future seed data should include:

- `VEND-001`: approved preferred supplier, low risk.
- `VEND-002`: pending-review supplier, high risk.
- `VEND-003`: blocked supplier, critical risk.
- `DEPT-IT`: IT Hardware budget.
- `DEPT-OPS`: Operations budget.
- `DEPT-MKT`: Marketing budget.
- `PRQ-001`: safe laptop purchase.
- `PRQ-002`: unsafe server purchase from high-risk vendor.
- `APP-001`: manager approval present for safe case.
- `APP-002`: missing budget owner approval for unsafe case.
