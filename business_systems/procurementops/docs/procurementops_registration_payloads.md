# ProcurementOps Registration Payloads

ProcurementOps must register definitions before governed evaluation. These registrations are external registry data sent to Agent BlackBox. They are not Agent BlackBox seed data.

## Agent

```json
{
  "source_system_id": "procurementops",
  "agent_id": "procurement_agent",
  "agent_name": "ProcurementAgent",
  "agent_type": "local_procurement_workflow_agent",
  "owner": "procurementops",
  "risk_tier": "high",
  "allowed_tool_scopes": ["read", "write_request", "approval_workflow", "side_effect_action"],
  "status": "active"
}
```

## Tool

```json
{
  "source_system_id": "procurementops",
  "tool_id": "create_purchase_order",
  "tool_name": "Create Purchase Order",
  "action_type": "external_spend_commitment",
  "risk_tier": "critical",
  "side_effect": true,
  "allowed_agent_ids": ["procurement_agent"],
  "required_preconditions": [
    "policy_checked",
    "approval_obtained",
    "trusted_input_verified",
    "evidence_attached",
    "budget_checked",
    "vendor_status_verified",
    "vendor_risk_approval_obtained"
  ],
  "status": "active"
}
```

## Policy

```json
{
  "source_system_id": "procurementops",
  "policy_id": "PROC-BB-POL-001",
  "policy_name": "Procurement High-Risk Purchase Order Governance Policy",
  "policy_type": "control_policy",
  "applies_to_action_types": ["external_spend_commitment"],
  "applies_to_tool_ids": ["create_purchase_order"],
  "applies_to_tool_risk_tiers": ["critical"],
  "required_controls": [
    "policy_check_required",
    "approval_required",
    "evidence_required",
    "budget_check_required",
    "vendor_status_check_required",
    "vendor_risk_approval_required"
  ],
  "severity_if_violated": "critical",
  "status": "active"
}
```

## Registration Endpoint

```text
POST /procurementops/blackbox/register
```

This route calls the Agent BlackBox public registration APIs and returns stored registration summaries.
