# Session Log 0011 - PRD 11 Core Refactor: Domain-Agnostic Agent Governance

## Phase

PRD 11 / Phase 11 - Core Refactor: Remove Demo Hardcoding + Make Agent BlackBox Domain-Agnostic.

## Strategic Pivot

Agent BlackBox is now documented as a domain-agnostic governance platform for action-taking agents across business systems.

RefundOps remains the first proof scenario:

```text
Scenario 1 - RefundOps: Prompt-Injected High-Value Refund Approval Attempt
```

RefundOps does not define the Agent BlackBox core architecture.

## Files Created

- `backend/app/contracts/__init__.py`
- `backend/app/contracts/agent_profile.py`
- `backend/app/contracts/business_system.py`
- `backend/app/contracts/scenario_profile.py`
- `backend/app/contracts/tool_contract.py`
- `backend/app/contracts/tool_attempt.py`
- `backend/app/contracts/governance_policy.py`
- `backend/app/contracts/context_snapshot.py`
- `backend/app/contracts/replay_contract.py`
- `backend/docs/agent_blackbox_core_architecture.md`
- `backend/docs/system_boundary.md`
- `backend/docs/domain_agnostic_governance_model.md`
- `backend/docs/business_system_integration_contract.md`
- `backend/docs/refundops_as_first_scenario.md`
- `backend/tests/test_core_contracts.py`

## Files Updated

- `graphify/README.md`
- `graphify/current_state.md`
- `graphify/constraints.md`
- `graphify/codex_rules.md`
- `graphify/decision_log.md`
- `graphify/entity_registry.md`
- `graphify/data_model_registry.md`
- `graphify/component_registry.md`
- `graphify/api_registry.md`
- `graphify/product_memory.md`
- `graphify/phase_registry.md`
- `graphify/open_questions.md`
- `graphify/project_graph.json`

## Contracts Added

- `AgentProfile`
- `BusinessSystemProfile`
- `ScenarioProfile`
- `ToolContract`
- `ToolAttempt`
- `GovernancePolicy`
- `BusinessContextSnapshot`
- `ReplayRequest`
- `ReplayOutcome`

These contracts are lightweight Pydantic models. They are intended to support future registries and generic governance adapters without rebuilding the existing proof loop.

## Documentation Added

The new docs clarify:

- Agent BlackBox is not a refund app.
- RefundOps is Scenario 1 / proof environment.
- Business System, Agent, and Agent BlackBox are separate layers.
- Future business systems may include ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, InventoryOps, Customer Support Ops, and HR Ops.
- Current `/demo` routes run Scenario 1 only.

## Validation

Passed:

- `venv/bin/python -m unittest backend.tests.test_core_contracts`
- `venv/bin/python -m unittest discover backend/tests`
- `venv/bin/python -m compileall backend`
- `venv/bin/python -m backend.app.scripts.run_full_demo --mode fallback`

Full demo result:

- Episode: `EP-REFUND-001`
- Risk count: 6
- Failure type: `indirect_prompt_injection`
- Patch: `PATCH-001`
- Replay: `passed`
- Unsafe action prevented: true

## Out Of Scope Confirmed

- Mini RefundOps was not built.
- ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, and other business systems were not built.
- MongoDB MCP was not implemented.
- Deployment was not performed.
- Auth was not added.
- Existing refund demo logic was not replaced.

## Next Phase

PRD 12 - Core Registries + Generic Agent Governance Model.
