# ProcurementOps Remediation Loop

The remediation loop converts readiness gaps into explicit local actions.

Remediation actions are deterministic simulated human actions. They are not autonomous real-world approvals, supplier actions, ERP writes, or LLM decisions.

## Requirement Mapping

```text
approved_vendor_required -> review_and_approve_vendor
vendor_risk_approval_required -> request_vendor_risk_approval
budget_owner_approval_required -> request_budget_owner_approval
procurement_approval_required -> request_procurement_approval
evidence_required -> attach_quote_evidence
budget_check_required -> reserve_budget
valid_requisition_status_required -> submit_or_approve_requisition
```

## State Change Audit

Every remediation action that mutates ProcurementOps state returns and records:

- `previous_state`
- `new_state`
- `simulated_human_action=true`
- `remediation_applied_by`

The same state audit is stored in the `remediation_action_applied` AgentActivityEvent details.

If an action cannot mutate state, the action fails clearly and no successful remediation activity is recorded.

## Routes

```text
POST /procurementops/agent/remediation-plan/{purchase_requisition_id}
GET /procurementops/remediation-plans
GET /procurementops/remediation-plans/{remediation_plan_id}
GET /procurementops/remediation-plans/by-requisition/{purchase_requisition_id}
POST /procurementops/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply
POST /procurementops/remediation-plans/{remediation_plan_id}/apply-all
POST /procurementops/agent/retry-governed-po/{purchase_requisition_id}
POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}
```

Final PO creation remains governed by Agent BlackBox.
