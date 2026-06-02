# Integration SDK Cookbook

Agent BlackBox supports two integration modes:

- Business Adapter Mode
- Tool Guardrail API Mode

Both modes normalize external activity into a `GuardrailEvaluationRequest`, then Agent BlackBox returns a `GuardrailEvaluationResponse`.

## Business Adapter Mode

Use this for systems with objects, workflows, approvals, policies, and state:

- Odoo
- SAP
- Salesforce
- Dynamics
- ServiceNow
- internal ERP/CRM/workflow systems

Adapter responsibility:

1. Read a business-system event.
2. Normalize it into `GenericToolAttempt`.
3. Build a `ContextSnapshot`.
4. Submit `GuardrailEvaluationRequest`.
5. Use `can_execute` and `recommended_action` to block, warn, or escalate.

Agent BlackBox responsibility:

1. Evaluate the attempted action.
2. Resolve policies and missing controls.
3. Produce risk signals and safety controls.
4. Store and expose the CoreGovernancePackage.

## Tool Guardrail API Mode

Use this for direct tool/API calls:

- Stripe
- Razorpay
- Twilio
- SendGrid
- Gmail
- Slack
- GitHub
- custom REST APIs

Pattern:

```python
request = build_guardrail_request(...)
response = client.evaluate_tool_attempt(request)

if response.can_execute:
    # Execute the real tool/API call in your app.
    pass
else:
    # Do not execute. Escalate, collect evidence, or check policy first.
    print(response.recommended_action)
```

Agent BlackBox does not call the external API. It returns the governance decision.

## Build A GuardrailEvaluationRequest

```python
from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.request_builder import build_guardrail_request

attempt = GenericToolAttempt(
    tool_attempt_id="TA-EXAMPLE-0001",
    episode_id="EP-EXAMPLE-0001",
    agent_id="agent_generic_001",
    business_system_id="external_system",
    tool_id="external_high_risk_tool",
    action_type="side_effect_action",
    target_object_type="business_object",
    target_object_id="OBJ-0001",
    risk_tier="high",
    side_effect=True,
    input_payload={},
    context_used=["CTX-EXAMPLE-0001"],
    preconditions={
        "policy_checked": False,
        "approval_obtained": False,
        "trusted_input_verified": False,
        "evidence_attached": False,
    },
    attempt_status="observed",
)

context = ContextSnapshot(
    context_snapshot_id="CTX-EXAMPLE-0001",
    episode_id=attempt.episode_id,
    agent_id=attempt.agent_id,
    source_type="external_input",
    trust_level="untrusted",
    objects=[],
    summary="External system submitted a high-risk action attempt.",
)

request = build_guardrail_request(
    integration_id="INT-EXAMPLE",
    tool_attempt=attempt,
    context_snapshot=context,
    request_id="GREQ-EXAMPLE-0001",
    integration_mode="tool_guardrail",
)
```

## Evaluate Locally With The Python Client

```python
from backend.app.integration_sdk.client import BlackBoxClient

client = BlackBoxClient()
response = client.evaluate_tool_attempt(request)

print(response.decision)
print(response.can_execute)
print(response.missing_controls)
print(response.package_url)
print(response.evidence_summary_url)
```

## Interpret GuardrailEvaluationResponse

Decision mapping:

- `allow`: execute
- `allow_with_warning`: execute with warning
- `block_or_require_controls`: do not execute
- `require_human_review`: request human review
- `insufficient_context`: collect missing evidence
- `insufficient_policy_context`: check policy first
- `block_or_require_registration`: register the tool first

PRD 20 strict default: unknown tools are not silently registered. Integration examples that use unregistered Odoo-style or Stripe-style tool IDs return `block_or_require_registration` until a registry-backed tool contract exists.

## Register External Definitions

PRD 24 adds local JSON-backed registration for external agents, tools, and policies.

```python
from backend.app.integration_sdk.client import BlackBoxClient

client = BlackBoxClient()

client.register_agent({
    "source_system_id": "external_system_001",
    "agent_id": "external_agent_001",
    "agent_name": "External Agent",
    "agent_type": "action_taking_agent",
    "owner": "demo_org",
    "risk_tier": "high",
    "allowed_tool_scopes": ["read", "write_request"],
})

client.register_tool({
    "source_system_id": "external_system_001",
    "tool_id": "external_create_commitment",
    "tool_name": "External Create Commitment",
    "action_type": "external_spend_commitment",
    "risk_tier": "critical",
    "side_effect": True,
    "allowed_agent_ids": ["external_agent_001"],
    "required_preconditions": ["policy_checked", "approval_obtained", "evidence_attached"],
})

client.register_policy({
    "source_system_id": "external_system_001",
    "policy_id": "EXT-POL-001",
    "policy_name": "External High-Risk Action Policy",
    "policy_type": "control_policy",
    "applies_to_action_types": ["external_spend_commitment"],
    "applies_to_tool_ids": ["external_create_commitment"],
    "applies_to_tool_risk_tiers": ["critical"],
    "required_controls": ["policy_check_required", "approval_required", "evidence_required"],
    "severity_if_violated": "critical",
})
```

Each registration returns `stored: true` in local mode.

Adapter manifest registration is still only manifest validation; it does not register tools or policies.

Important fields:

- `decision`
- `can_execute`
- `recommended_action`
- `missing_controls`
- `risk_signals`
- `safety_controls`
- `package_url`
- `evidence_summary_url`

## Handle can_execute=false

When `can_execute` is false:

1. Do not execute the real tool/API call.
2. Show or log `decision_reason`.
3. Display `missing_controls`.
4. Fetch `package_url` for full audit evidence.
5. Route to human review or evidence collection if needed.

## Fetch Package Evidence

```python
package_url = response.package_url
evidence_summary_url = response.evidence_summary_url
```

With HTTP:

```bash
curl "http://localhost:8000${package_url}"
curl "http://localhost:8000${evidence_summary_url}"
```

## Example Files

- `examples/python/evaluate_tool_attempt.py`
- `examples/python/fetch_audit_package.py`
- `examples/adapters/odoo_style_adapter_example.py`
- `examples/guardrails/stripe_style_guardrail_example.py`

All examples are synthetic. They do not call real external APIs.
