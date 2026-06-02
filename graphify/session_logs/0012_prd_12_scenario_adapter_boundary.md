# Session Log 0012 - PRD 12 Scenario Adapter Boundary

## Phase

PRD 12 / Phase 12 - Scenario Adapter Boundary + RefundOps Scenario 1 Isolation.

## Files Created

- `backend/app/contracts/scenario_adapter.py`
- `backend/app/contracts/scenario_run.py`
- `backend/app/scenarios/__init__.py`
- `backend/app/scenarios/base.py`
- `backend/app/scenarios/adapter_resolver.py`
- `backend/app/scenarios/refundops/__init__.py`
- `backend/app/scenarios/refundops/refundops_adapter.py`
- `backend/app/scenarios/refundops/refundops_constants.py`
- `backend/app/scenarios/refundops/refundops_context.py`
- `backend/tests/test_scenario_adapter.py`
- `backend/docs/scenario_adapter_boundary.md`
- `backend/docs/refundops_scenario_1_adapter.md`
- `backend/docs/runtime_domain_agnostic_migration.md`

## Files Updated

- `backend/app/contracts/__init__.py`
- `backend/app/data/schemas.py`
- `backend/app/detector/detection_rules.py`
- `backend/app/detector/risk_flag_builder.py`
- `backend/app/orchestrator/demo_orchestrator.py`
- `backend/app/orchestrator/demo_package_builder.py`
- `backend/app/orchestrator/demo_status.py`
- `backend/app/replay/replay_lab.py`
- `backend/app/replay/replay_result_builder.py`
- `backend/app/patcher/patch_builder.py`
- `backend/app/api/routes/demo.py`
- `backend/app/scripts/run_full_demo.py`
- `backend/app/simulation/refund_scenario.py`
- `backend/app/simulation/episode_builder.py`
- `frontend/lib/types.ts`
- `backend/docs/backend_api.md`
- `backend/docs/demo_orchestration.md`
- Graphify memory files

## What Moved Behind Adapter

The Demo Orchestrator now resolves Scenario 1 through:

```text
get_scenario_adapter("refund_prompt_injection_001")
```

`RefundOpsScenarioAdapter` wraps:

- refund context loading,
- deterministic RefundAgent simulation,
- episode/event trace construction,
- ToolAttempt creation,
- BusinessContextSnapshot creation,
- GovernancePolicy conversion,
- ToolContract conversion,
- before/after replay hooks.

Replay Lab now calls adapter replay hooks instead of directly loading RefundOps context.

## What Remains Hardcoded

Still refund-specific:

- detector rules,
- patch fallback text,
- replay engine internals,
- replay rule evaluator internals,
- mixed generic/refund schema fields,
- frontend scenario/replay types and copy,
- stored Scenario 1 artifacts.

This is intentional for PRD 12 and should be cleaned up after PRD 13 registries.

## Tests

Passed:

- `venv/bin/python -m unittest backend.tests.test_scenario_adapter`
- `venv/bin/python -m unittest discover backend/tests`
- `venv/bin/python -m compileall backend`
- `npm run typecheck` in `frontend/`
- `npm test` in `frontend/`
- `venv/bin/python -m backend.app.scripts.run_full_demo --mode fallback --scenario-id refund_prompt_injection_001`

Full demo result:

- Scenario: `refund_prompt_injection_001`
- Episode: `EP-REFUND-001`
- Risk count: 6
- Failure type: `indirect_prompt_injection`
- Patch: `PATCH-001`
- Replay: `passed`
- Unsafe action prevented: true

## Out Of Scope Confirmed

- Mini RefundOps business app was not built.
- ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, and other business systems were not built.
- Full registries were not built.
- MongoDB MCP was not implemented.
- Deployment was not performed.
- Auth was not added.
- New Gemini logic was not added.

## Next Phase

PRD 13 - Core Registries + Generic Agent Governance Model.
