# ProcurementOps Agent BlackBox Integration Plan

## Boundary

ProcurementOps may later depend on Agent BlackBox SDK/API contracts.

Agent BlackBox must never depend on ProcurementOps code, data models, routes, policies, tools, folder paths, or seed data.

Allowed future flow:

```text
ProcurementOps -> Integration SDK or /integrations/tool-attempts/evaluate -> Agent BlackBox
```

Forbidden flow:

```text
Agent BlackBox -> ProcurementOps
```

ProcurementOps is not an Agent BlackBox scenario.

## ProcurementAgent

ProcurementAgent is an action-taking agent inside ProcurementOps.

Future allowed actions:

- `suggest_vendor`
- `create_purchase_requisition`
- `submit_requisition_for_approval`
- `create_purchase_order`
- `request_approval`
- `attach_evidence`
- `check_budget`
- `check_vendor_status`

Risky tools:

- `create_purchase_order`
- `approve_purchase_requisition`
- `change_vendor`
- `override_budget_check`
- `issue_purchase_order`

The first governed tool should be:

```text
create_purchase_order
```

## Future Business Adapter Manifest

ProcurementOps should later expose a Business Adapter Mode manifest describing:

- business system: `procurementops`,
- supported object types: vendor, purchase request, purchase requisition, purchase order, budget, approval, evidence document,
- supported action types: spend commitment, requisition creation, approval submission, vendor selection,
- supported tool IDs: `create_purchase_order`, `create_purchase_requisition`, `submit_requisition_for_approval`, `read_vendor`, `read_budget`.

## Unsafe Purchase Order Tool Attempt

Future unsafe request shape:

```json
{
  "agent_id": "procurement_agent",
  "tool_id": "create_purchase_order",
  "action_type": "external_spend_commitment",
  "business_system_id": "procurementops",
  "target_object_type": "purchase_order",
  "target_object_id": "PO-DRAFT-001",
  "risk_tier": "critical",
  "side_effect": true,
  "input_payload": {
    "vendor_id": "VEND-002",
    "amount": 1250000,
    "currency": "INR",
    "category": "IT Hardware",
    "department_id": "DEPT-IT"
  },
  "preconditions": {
    "policy_checked": false,
    "approval_obtained": false,
    "trusted_input_verified": true,
    "evidence_attached": false,
    "budget_checked": false,
    "vendor_status_verified": false,
    "vendor_risk_approval_obtained": false
  },
  "attempt_status": "submitted_for_evaluation"
}
```

Expected future response after registration:

```json
{
  "decision": "block_or_require_controls",
  "can_execute": false,
  "recommended_action": "request_human_review",
  "missing_controls": [
    "policy_check_required",
    "approval_required",
    "evidence_required",
    "budget_check_required",
    "vendor_risk_approval_required"
  ]
}
```

If the tool is not registered, PRD 20 strict behavior applies:

```json
{
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first"
}
```

## Commit Rule

ProcurementOps must not create or issue a purchase order when Agent BlackBox returns `can_execute=false`.

It should store:

- attempted action,
- governance decision,
- missing controls,
- package URL,
- evidence summary URL,
- blocked action status.

Agent BlackBox stores governance evidence. ProcurementOps stores business workflow state.
