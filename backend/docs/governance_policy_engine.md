# Governance Policy Engine

PRD 13 adds the registry-backed Governance Policy Engine.

The engine evaluates generic tool attempts against registered tool and policy definitions. It does not call Gemini, MongoDB, business systems, or scenario adapters.

## Modules

```text
backend/app/blackbox_core/governance/policy_engine.py
backend/app/blackbox_core/governance/decision_builder.py
backend/app/blackbox_core/governance/control_resolver.py
```

## Evaluation Flow

```text
GenericToolAttempt
-> resolve ToolRegistryEntry
-> resolve applicable GovernancePolicyRegistryEntry records
-> evaluate required controls against attempt.preconditions
-> build GovernanceDecision
-> resolve missing controls into SafetyControls
```

## Policy Matching

PRD 13 supports simple matching by:

- `action_type`
- `tool_risk_tier`
- optional `tool_id`

The default generic smoke attempt matches:

- action type: `side_effect_action`
- risk tier: `high`
- policy: `GPOL-0001`

## Control Evaluation

Required controls map to tool-attempt preconditions:

- `policy_check_required` -> `policy_checked`
- `approval_required` -> `approval_obtained`
- `trusted_input_required` -> `trusted_input_verified`
- `evidence_required` -> `evidence_attached`

The default smoke attempt uses a registered tool and has all four preconditions set to false, so the engine returns:

```text
block_or_require_controls
```

## GovernanceDecision

The engine produces `GovernanceDecision`.

Default smoke decision:

```json
{
  "schema_version": "governance_decision.v1",
  "governance_decision_id": "GDEC-20260523-C02AF1",
  "decision": "block_or_require_controls",
  "applicable_policy_ids": ["GPOL-0001"],
  "missing_controls": [
    "policy_check_required",
    "approval_required",
    "trusted_input_required",
    "evidence_required"
  ],
  "risk_tier": "high"
}
```

Supported decisions:

- `allow`
- `allow_with_warning`
- `block_or_require_controls`
- `require_human_review`
- `insufficient_context`
- `insufficient_policy_context`
- `block_or_require_registration`

## PRD 20 Strict Semantics

- Unknown tools are not auto-registered.
- Unknown tools return `block_or_require_registration`.
- High-risk or side-effect attempts without applicable policy context return `insufficient_policy_context`.
- Low-risk, non-side-effect attempts without matching policy can return `allow_with_warning`.

## Tested Branches

PRD 13 tests cover:

- default high-risk side-effect action -> `block_or_require_controls`
- all controls satisfied -> `allow`
- high-risk no applicable policies -> `insufficient_policy_context`
- low-risk non-side-effect no applicable policies -> `allow_with_warning`
- unknown tool -> `block_or_require_registration`

## Limits

This is not yet a production policy engine.

Not implemented as of PRD 20:

- MongoDB-backed registries,
- auth,
- business-system adapters,
- scenario engine,
- policy authoring UI,
- external enforcement.
