# ProcurementOps Lean System Capabilities

ProcurementOps is now a lean procurement workflow system, not only a single purchase-order governance proof.

## Implemented Capabilities

- Vendor review and status changes.
- Purchase request creation, submission, approval, and rejection.
- Evidence attachment to procurement objects.
- Purchase requisition creation from approved requests.
- Approval request and decision workflow.
- Budget availability check and local reservation.
- Purchase order submit, approve, and cancel lifecycle.
- Blocked action review, remediation planning, and closure.
- Governed action history enrichment with related procurement context.
- Deterministic ProcurementAgent helper methods.

## Agent BlackBox Role

Agent BlackBox continues to govern `create_purchase_order`.

Other workflows are local ProcurementOps capabilities in PRD 27. They prepare the system for future governance without increasing registration complexity in this phase.

## Not Implemented

- ProcurementOps frontend.
- MongoDB/MCP.
- Auth/deployment.
- Real ERP/procurement connector.
- Supplier network.
- Invoice matching.
- Payment processing.
- Contract lifecycle management.
- Production persistence or concurrency control.

## Future Governance Candidates

- `approve_high_risk_vendor`
- `override_budget_check`
- `issue_purchase_order`
- `approve_rejected_requisition`

These are documented candidates only. They are not Agent BlackBox-governed tools in PRD 27.
