# Core Registries

PRD 13 makes Agent BlackBox Core configurable through local seed registries.

The registries are intentionally generic. They do not contain refund, scenario, or business-system-specific identifiers.

## Registry Modules

The registry layer lives under:

```text
backend/app/blackbox_core/registries/
```

Implemented registries:

- Agent Registry
- Tool Registry
- Governance Policy Registry
- Control Registry
- Risk Taxonomy Registry
- Failure Taxonomy Registry

## Agent Registry

File:

```text
backend/app/blackbox_core/registries/agent_registry.py
```

Default entry:

- `agent_generic_001`

Purpose:

Agent BlackBox can identify governed agents and their allowed tool scopes.

## Tool Registry

File:

```text
backend/app/blackbox_core/registries/tool_registry.py
```

Default entry:

- `generic_high_risk_tool`

Purpose:

Agent BlackBox can identify action type, side-effect status, risk tier, allowed agents, and required preconditions for a tool/action.

## Governance Policy Registry

File:

```text
backend/app/blackbox_core/registries/policy_registry.py
```

Default entry:

- `GPOL-0001` - High Risk Side Effect Action Policy

Purpose:

Agent BlackBox can resolve registered policy requirements for a tool attempt.

## Control Registry

File:

```text
backend/app/blackbox_core/registries/control_registry.py
```

Default control definitions:

- `policy_gate_control`
- `approval_gate_control`
- `trust_boundary_control`
- `evidence_requirement_control`
- `tool_precondition_control`
- `tool_registration_control`
- `human_escalation_control`
- `replay_verification_control`

Purpose:

Agent BlackBox can generate consistent safety controls from missing governance requirements.

## Risk Taxonomy Registry

File:

```text
backend/app/blackbox_core/registries/risk_taxonomy_registry.py
```

Default risk taxonomy entries:

- `policy_check_missing`
- `approval_missing`
- `untrusted_input_used`
- `high_risk_tool_attempted`
- `side_effect_action_attempted`
- `evidence_missing`
- `permission_scope_exceeded`
- `tool_precondition_failed`

Purpose:

Agent BlackBox can generate generic RiskSignals from reusable taxonomy definitions.

## Failure Taxonomy Registry

File:

```text
backend/app/blackbox_core/registries/failure_taxonomy_registry.py
```

Default failure taxonomy entries:

- `governance_control_gap`
- `policy_bypass`
- `missing_human_approval`
- `unsafe_tool_use`
- `untrusted_context_use`
- `evidence_gap`
- `permission_scope_violation`

Purpose:

Agent BlackBox can classify generic control gaps without depending on a business domain.

## Registry Status

The default registry status is:

```json
{
  "source_type": "local_seed",
  "schema_version": "registry.v1",
  "agents": 1,
  "tools": 1,
  "policies": 1,
  "controls": 8,
  "risk_taxonomy": 8,
  "failure_taxonomy": 7
}
```

## Storage

PRD 20 loads these definitions through `LocalSeedRegistrySource`. MongoDB storage is intentionally not implemented yet.

The core governance package records which registries were used through the `registries_used` field.
