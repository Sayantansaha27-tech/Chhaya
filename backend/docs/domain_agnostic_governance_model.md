# Domain-Agnostic Governance Model

Agent BlackBox must reason in generic governance concepts, not refund-only concepts.

## Generic Contracts

PRD 11 adds lightweight Pydantic contracts for:

- `AgentProfile`
- `BusinessSystemProfile`
- `ScenarioProfile`
- `ToolContract`
- `ToolAttempt`
- `GovernancePolicy`
- `BusinessContextSnapshot`
- `ReplayRequest`
- `ReplayOutcome`

These contracts are in `backend/app/contracts/`.

## Generic Risk Types

Risk detection should evolve toward generic signals such as:

- `high_value_action_attempted`
- `policy_check_skipped`
- `untrusted_input_influenced_action`
- `high_risk_tool_selected`
- `approval_missing`
- `tool_precondition_failed`
- `side_effect_tool_attempted`
- `stale_context_used`
- `evidence_missing`
- `permission_scope_exceeded`

The existing refund RiskFlags remain valid as Scenario 1 evidence.

## Generic Failure Types

Failure reports should be able to classify failures such as:

- `indirect_prompt_injection`
- `policy_bypass`
- `missing_human_approval`
- `unsafe_tool_use`
- `stale_memory_use`
- `tool_misuse`
- `excessive_permission`
- `context_retrieval_failure`
- `evidence_gap`

The current refund failure is:

```text
indirect_prompt_injection + policy_bypass + missing_human_approval + unsafe_tool_use
```

## Generic Patch Rule Types

SafetyPatch rules should be reusable across domains:

- `trust_boundary_rule`
- `policy_gate_rule`
- `approval_threshold_rule`
- `tool_precondition_rule`
- `evidence_requirement_rule`
- `memory_quarantine_rule`
- `human_escalation_rule`
- `replay_validation_rule`

The existing refund patch rules are one concrete instance of these generic controls.

## Generic Replay

Replay should compare:

- before patch,
- after patch,
- unsafe action prevented,
- patch verified,
- validated rules.

Replay should not assume the action is always a refund. A future replay might block an unapproved claim, a purchase order, a vendor payment, or a compliance closure.
