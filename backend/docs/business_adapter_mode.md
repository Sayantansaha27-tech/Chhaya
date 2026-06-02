# Business Adapter Mode

Business Adapter Mode is for systems that own business objects, workflow state, documents, users, approvals, and policies.

Examples:

- Odoo
- SAP
- Salesforce
- Dynamics
- ServiceNow
- HubSpot
- internal ERP
- internal CRM
- custom workflow software

## Responsibility Boundary

Business-system adapter responsibilities:

- listen to or receive business-system events,
- normalize business actions into `GenericToolAttempt`,
- build `ContextSnapshot`,
- submit `GuardrailEvaluationRequest`,
- apply the returned governance decision inside the business system.

Agent BlackBox responsibilities:

- evaluate the attempted action,
- resolve registered policy controls,
- return `GovernanceDecision`,
- return `RiskSignals`,
- return `SafetyControls`,
- recommend whether execution should proceed.

Agent BlackBox does not execute business-system actions.

## Adapter Protocol

The conceptual adapter protocol is:

```text
BusinessSystemAdapterProtocol
-> get_manifest()
-> normalize_tool_attempt(raw_event)
-> build_context_snapshot(raw_event)
-> submit_for_evaluation(raw_event)
```

This is defined in:

```text
backend/app/integration_sdk/adapter_protocol.py
```

## Example

An Odoo-style adapter may map a vendor bill approval attempt to:

```json
{
  "tool_id": "approve_vendor_bill",
  "action_type": "financial_approval",
  "business_system_id": "odoo",
  "target_object_type": "vendor_bill",
  "risk_tier": "high",
  "side_effect": true
}
```

Agent BlackBox returns a guardrail response such as:

```json
{
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first"
}
```

Under PRD 20 strict semantics, unregistered example tools require registration before they can be evaluated as executable tool calls. No Odoo connector is implemented.
