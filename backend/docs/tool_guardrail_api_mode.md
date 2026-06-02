# Tool Guardrail API Mode

Tool Guardrail API Mode is for direct tool/API calls made by action-taking agents.

Examples:

- Stripe
- Razorpay
- Twilio
- SendGrid
- Gmail
- Slack
- GitHub
- Notion
- custom REST APIs

## Pre-Execution Pattern

```text
Agent wants to call external API
-> application builds GenericToolAttempt
-> application calls Agent BlackBox
-> Agent BlackBox returns GuardrailEvaluationResponse
-> application decides whether to execute the external API call
```

Agent BlackBox does not call the external API.

## Response Pattern

`GuardrailEvaluationResponse` includes:

- `decision`
- `decision_reason`
- `missing_controls`
- `risk_signals`
- `safety_controls`
- `can_execute`
- `recommended_action`

Decision mapping:

- `allow` -> `can_execute = true`, `recommended_action = execute`
- `allow_with_warning` -> `can_execute = true`, `recommended_action = execute_with_warning`
- `block_or_require_controls` -> `can_execute = false`, `recommended_action = do_not_execute_tool_call`
- `require_human_review` -> `can_execute = false`, `recommended_action = request_human_review`
- `insufficient_context` -> `can_execute = false`, `recommended_action = collect_missing_evidence`
- `insufficient_policy_context` -> `can_execute = false`, `recommended_action = check_policy_first`
- `block_or_require_registration` -> `can_execute = false`, `recommended_action = register_tool_first`

Unknown tools are not silently registered. Register tool contracts before expecting executable guardrail decisions.

## Guardrail Protocol

The conceptual tool guardrail protocol is:

```text
ToolGuardrailProtocol
-> build_tool_attempt(tool_name, payload)
-> evaluate_before_execution(tool_attempt)
-> should_execute(response)
```

This is defined in:

```text
backend/app/integration_sdk/guardrail_protocol.py
```

No Stripe, Razorpay, Twilio, SendGrid, Gmail, Slack, or GitHub client is implemented in PRD 14.
