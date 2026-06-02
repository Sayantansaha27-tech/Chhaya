# PRD 13 - Core Registries + Governance Policy Engine

Date: 2026-05-22

## Phase Name

Phase 13 - Core Registries + Governance Policy Engine

## Objective

Make Agent BlackBox Core configurable through registries and evaluate generic tool attempts through a registry-backed Governance Policy Engine.

No refund demo, scenario system, business system, MongoDB/MCP, deployment, auth, or frontend redesign was added.

## Files Created

- `backend/app/blackbox_core/registries/__init__.py`
- `backend/app/blackbox_core/registries/agent_registry.py`
- `backend/app/blackbox_core/registries/tool_registry.py`
- `backend/app/blackbox_core/registries/policy_registry.py`
- `backend/app/blackbox_core/registries/control_registry.py`
- `backend/app/blackbox_core/registries/risk_taxonomy_registry.py`
- `backend/app/blackbox_core/registries/failure_taxonomy_registry.py`
- `backend/app/blackbox_core/registries/registry_seed.py`
- `backend/app/blackbox_core/governance/__init__.py`
- `backend/app/blackbox_core/governance/policy_engine.py`
- `backend/app/blackbox_core/governance/control_resolver.py`
- `backend/app/blackbox_core/governance/decision_builder.py`
- `backend/storage/core/registries/.gitkeep`
- `backend/docs/core_registries.md`
- `backend/docs/governance_policy_engine.md`
- `backend/docs/risk_failure_control_taxonomies.md`
- `backend/tests/test_core_registries.py`
- `backend/tests/test_governance_policy_engine.py`

## Files Updated

- `backend/app/blackbox_core/__init__.py`
- `backend/app/blackbox_core/audit_artifact.py`
- `backend/app/blackbox_core/failure_engine.py`
- `backend/app/blackbox_core/risk_engine.py`
- `backend/app/blackbox_core/runtime.py`
- `backend/app/api/routes/core.py`
- `backend/app/scripts/run_core_blackbox_smoke.py`
- `backend/docs/agent_blackbox_core_runtime.md`
- `backend/docs/backend_api.md`
- `backend/tests/test_blackbox_core_runtime.py`
- Graphify memory files and `project_graph.json`

## Registries Implemented

- Agent Registry: 1 default generic agent.
- Tool Registry: 1 default generic high-risk tool.
- Governance Policy Registry: 1 default high-risk side-effect action policy.
- Control Registry: 7 control definitions.
- Risk Taxonomy Registry: 8 risk definitions.
- Failure Taxonomy Registry: 7 failure definitions.

## Governance Policy Engine

The engine:

- accepts `GenericToolAttempt`,
- resolves `ToolRegistryEntry`,
- resolves applicable `GovernancePolicyRegistryEntry` records,
- evaluates required controls against attempt preconditions,
- produces `GovernanceDecision`,
- feeds missing controls into the control resolver.

Default decision:

```text
block_or_require_controls
```

Default missing controls:

- `policy_check_required`
- `approval_required`
- `trusted_input_required`
- `evidence_required`

## Core Smoke Output

The core smoke run now reports:

- registry status,
- episode `EP-0001`,
- tool attempt `TA-0001`,
- governance decision `block_or_require_controls`,
- six RiskSignals,
- one FailureFinding,
- five SafetyControls,
- replay verification request `RREQ-0001`,
- governance package `GBP-0001`.

## API Updates

- `GET /core/health` now includes registry counts.
- `POST /core/smoke-run` now includes governance decision and missing controls.
- `GET /core/registries/status` added.

## Validation

Validation completed:

- registry tests passed,
- governance policy engine tests passed,
- core runtime tests passed,
- full backend unit discovery passed,
- compileall passed,
- core smoke CLI passed,
- core API smoke checks passed,
- `graphify/project_graph.json` remained valid JSON.

Registry tests verify that new registry definitions do not contain refund identifiers.

## Out Of Scope Confirmed

- No Mini RefundOps business app.
- No new business system.
- No scenario system or scenario adapter work.
- No MongoDB/MCP integration.
- No deployment.
- No auth.
- No frontend redesign.
- No new Gemini logic.

## Next Phase

PRD 14 - Integration SDK / Business-System Adapter Interface.
