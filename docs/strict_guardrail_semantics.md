# Strict Guardrail Semantics

PRD 20 changes Agent BlackBox guardrails from permissive prototype behavior toward safer integration behavior.

## Decision Rules

| Case | Decision | Can execute | Recommended action |
| --- | --- | --- | --- |
| Registered tool, policy applies, controls satisfied | `allow` | yes | `execute` |
| Registered tool, low-risk, no side effect, no policy | `allow_with_warning` | yes | `execute_with_warning` |
| Registered tool, high-risk or side-effect, no policy | `insufficient_policy_context` | no | `check_policy_first` |
| Registered tool, policy applies, controls missing | `block_or_require_controls` or `require_human_review` | no | depends on decision |
| Unknown tool | `block_or_require_registration` | no | `register_tool_first` |

## Unknown Tools

Unknown tools are not silently registered.

For integration evaluations, an unknown tool returns:

```json
{
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first",
  "missing_controls": ["tool_registration_required"]
}
```

The response may include additional missing controls if a generic policy matched by risk tier or action type.

## Why This Matters

A governance product should fail closed for risky external actions. Allowing high-risk or side-effect actions without registered tool and policy context would make the platform unsafe before real business systems are connected.
