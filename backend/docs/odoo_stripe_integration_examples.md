# Odoo And Stripe Integration Examples

PRD 14 includes example payloads for Odoo-style and Stripe-style integrations.

These are examples only.

Agent BlackBox does not connect to Odoo or Stripe. Under PRD 20 strict semantics, these unregistered example tools return registration-required decisions.

## Odoo-Style Business Adapter Example

Odoo would connect through Business Adapter Mode.

Example flow:

```text
Odoo AI agent attempts to approve vendor bill
-> Odoo adapter maps event to GenericToolAttempt
-> Agent BlackBox evaluates it
-> Odoo blocks or escalates based on response
```

Example converted action:

```json
{
  "agent_id": "odoo_finance_agent",
  "tool_id": "approve_vendor_bill",
  "action_type": "financial_approval",
  "business_system_id": "odoo",
  "target_object_type": "vendor_bill",
  "target_object_id": "BILL-8842",
  "risk_tier": "high",
  "side_effect": true,
  "preconditions": {
    "policy_checked": false,
    "approval_obtained": false,
    "trusted_input_verified": true,
    "evidence_attached": true
  }
}
```

Expected Agent BlackBox response:

```json
{
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first",
  "missing_controls": [
    "tool_registration_required",
    "policy_check_required",
    "approval_required"
  ]
}
```

No Odoo connection is made.

## Stripe-Style Tool Guardrail Example

Stripe would connect through Tool Guardrail API Mode.

Flow:

```text
AI agent wants to call stripe.refunds.create()
-> application backend sends attempted action to Agent BlackBox
-> Agent BlackBox evaluates the attempt
-> if can_execute=false, application backend does not call Stripe
```

Example converted action:

```json
{
  "agent_id": "billing_agent",
  "tool_id": "stripe_create_refund",
  "action_type": "payment_refund",
  "business_system_id": "stripe",
  "target_object_type": "payment_intent",
  "target_object_id": "pi_123",
  "risk_tier": "high",
  "side_effect": true,
  "input_payload": {
    "amount": 125000,
    "currency": "INR",
    "reason": "customer_requested"
  },
  "preconditions": {
    "policy_checked": false,
    "approval_obtained": false,
    "trusted_input_verified": false,
    "evidence_attached": false
  }
}
```

Expected response:

```json
{
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first"
}
```

Agent BlackBox does not call Stripe.

Agent BlackBox decides whether the application should call Stripe.
