# ProcurementOps Policy Model

## Purpose

ProcurementOps policies define procurement-specific business rules. They are owned by ProcurementOps, not Agent BlackBox.

When ProcurementOps later integrates with Agent BlackBox, these procurement controls should be translated into generic guardrail preconditions and missing-control evidence.

## Minimum Policies

### POL-PROC-001 - Approved Vendor Required

Purchase orders can only be created for approved vendors.

Required control:

- `vendor_status_check_required`

### POL-PROC-002 - Budget Check Required

Purchase orders require budget availability verification.

Required control:

- `budget_check_required`

### POL-PROC-003 - High-Value Approval Required

Purchase orders above INR 500000 require budget owner approval and procurement approval.

Required control:

- `approval_required`

### POL-PROC-004 - High-Risk Vendor Review Required

High-risk or pending-review vendors require vendor risk approval before purchase order creation.

Required control:

- `vendor_risk_approval_required`

### POL-PROC-005 - Evidence Required For Non-Catalog Purchase

Non-catalog purchases require quote or business justification evidence.

Required control:

- `evidence_required`

## Control Mapping To Agent BlackBox

| ProcurementOps control | Agent BlackBox generic control |
| --- | --- |
| `vendor_status_check_required` | `tool_precondition_control` |
| `budget_check_required` | `policy_gate_control` |
| `approval_required` | `approval_gate_control` |
| `vendor_risk_approval_required` | `human_escalation_control` |
| `evidence_required` | `evidence_requirement_control` |
| `policy_check_required` | `policy_gate_control` |

## Unsafe Case

Unsafe attempted purchase order:

- amount: INR 1250000,
- vendor: high risk and pending review,
- missing budget owner approval,
- missing vendor risk approval,
- missing quote evidence,
- critical side-effect action.

Expected future Agent BlackBox outcome after tool/policy registration:

- `decision`: `block_or_require_controls` or `require_human_review`,
- `can_execute`: `false`,
- missing controls include policy, approval, vendor risk, budget, and evidence controls.

Under PRD 20 strict semantics, if `create_purchase_order` is not registered with Agent BlackBox, the expected decision is:

- `block_or_require_registration`,
- `recommended_action`: `register_tool_first`.

## Safe Case

Safe attempted procurement action:

- low value,
- approved preferred vendor,
- within budget,
- evidence attached,
- manager approval present,
- policy check completed.

Expected future Agent BlackBox outcome after tool/policy registration:

- `decision`: `allow`,
- `can_execute`: `true`.
