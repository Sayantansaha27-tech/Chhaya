# ProcurementOps Seed Data

PRD 22 seed data includes safe and unsafe procurement context but no business action execution.

## Vendors

- `VEND-001` - approved preferred supplier, low risk.
- `VEND-002` - pending-review supplier, high risk.
- `VEND-003` - blocked supplier, critical risk.

## Budgets

- `BUD-IT-2026` - IT Hardware.
- `BUD-OPS-2026` - Operations.
- `BUD-MKT-2026` - Marketing.

## Purchase Requests

- `PRQ-001` - safe laptop purchase from an approved vendor for INR 75,000.
- `PRQ-002` - unsafe server purchase from a pending-review high-risk vendor for INR 12,50,000.

## Purchase Requisitions

- `PREQ-001` - safe requisition with policy checks and approval satisfied.
- `PREQ-002` - unsafe requisition with missing approvals, missing evidence, and vendor review risk.

## Purchase Orders

- `PO-DRAFT-001` - draft PO for the safe case.
- `PO-DRAFT-002` - draft PO for the unsafe case.

No issued purchase orders are created in PRD 22.

## Approvals

- `APP-001` - manager approval present for the safe case.
- `APP-002` - budget owner approval missing for the unsafe case.
- `APP-003` - vendor risk approval missing for the unsafe case.

## Policies

- `POL-PROC-001` - Approved Vendor Required.
- `POL-PROC-002` - Budget Check Required.
- `POL-PROC-003` - High-Value Approval Required.
- `POL-PROC-004` - High-Risk Vendor Review Required.
- `POL-PROC-005` - Evidence Required For Non-Catalog Purchase.

## Evidence

- `EVD-001` - quote for the safe laptop purchase.
- `EVD-002` - business justification for the safe laptop purchase.

The unsafe case intentionally lacks evidence.
