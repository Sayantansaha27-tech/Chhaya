# PRD 12.1 - Remove Demo Runtime + Build Core Agent Governance Runtime

Date: 2026-05-22

## Phase Name

Phase 12 - Remove Demo Runtime + Build Core Agent Governance Runtime

## Strategic Shift

PRD 12.1 stops preserving the refund demo as the core architectural constraint.

Agent BlackBox core is now a generic governance runtime. The old RefundAgent / RefundOps flow remains in the repository as legacy/proof-of-concept material, but it no longer defines the core product path or the core acceptance gate.

## Files Created

- `backend/app/blackbox_core/__init__.py`
- `backend/app/blackbox_core/episode.py`
- `backend/app/blackbox_core/event_recorder.py`
- `backend/app/blackbox_core/action_attempt.py`
- `backend/app/blackbox_core/context_capture.py`
- `backend/app/blackbox_core/policy_evaluator.py`
- `backend/app/blackbox_core/risk_engine.py`
- `backend/app/blackbox_core/failure_engine.py`
- `backend/app/blackbox_core/control_engine.py`
- `backend/app/blackbox_core/replay_request.py`
- `backend/app/blackbox_core/audit_artifact.py`
- `backend/app/blackbox_core/storage.py`
- `backend/app/blackbox_core/runtime.py`
- `backend/app/api/routes/core.py`
- `backend/app/scripts/run_core_blackbox_smoke.py`
- `backend/tests/test_blackbox_core_runtime.py`
- `backend/docs/agent_blackbox_core_runtime.md`
- `backend/docs/refund_demo_archival_note.md`
- `backend/docs/core_runtime_vs_business_systems.md`
- `backend/storage/core/.gitkeep`
- `graphify/session_logs/0012_prd_12_remove_demo_runtime_core_blackbox.md`

## Files Updated

- `backend/app/api/main.py`
- `backend/docs/backend_api.md`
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

## Core Runtime Behavior

The new core smoke flow runs without RefundAgent, RefundOps, scenario IDs, refund tools, refund policies, patch IDs, or replay IDs.

The flow:

```text
Create generic episode
-> record generic events
-> record generic tool attempt
-> attach generic context snapshot
-> evaluate generic governance policy
-> generate generic risk signals
-> generate generic failure finding
-> generate generic safety controls
-> create replay verification request
-> create CoreGovernancePackage
```

Smoke output:

- Episode: `EP-0001`
- Tool attempt: `TA-0001`
- Risk signals: 6
- Failure findings: 1
- Safety controls: 5
- Replay verification request: `RREQ-0001`
- Governance status: `controls_generated`

## Generic Models Added

- `AgentRuntimeProfile`
- `GenericAgentEpisode`
- `GenericAgentEvent`
- `GenericToolAttempt`
- `ContextSnapshot`
- `GenericGovernancePolicy`
- `PolicyEvaluationResult`
- `RiskSignal`
- `FailureFinding`
- `SafetyControl`
- `ReplayVerificationRequest`
- `CoreGovernancePackage`

## API Added

- `GET /core/health`
- `POST /core/smoke-run`

These endpoints do not call refund or scenario modules.

## Storage

Core runtime writes local JSON to:

```text
backend/storage/core/EP-0001_governance_package.json
```

No MongoDB writes were added.

## Legacy Refund Demo Status

The old refund flow remains in place as legacy/proof-of-concept code. It was not deleted or rebuilt.

Known remaining legacy areas:

- RefundAgent simulation,
- RefundOps seed data,
- scenario adapter boundary from the earlier PRD 12 pass,
- detector/patcher/replay/demo orchestration for `EP-REFUND-001`,
- frontend dashboard for the old proof story,
- local legacy artifacts in `backend/storage/`.

These are no longer the core acceptance gate.

## Validation

Validation completed:

- core runtime unit tests passed,
- full backend unit discovery passed,
- compileall passed,
- core smoke CLI passed,
- core API health and smoke endpoints passed,
- `graphify/project_graph.json` remained valid JSON.

The core import test verifies `backend/app/blackbox_core/` does not import or contain refund runtime identifiers such as `refund_agent`, `refund_scenario`, `refund_prompt_injection`, `propose_refund`, `POL-REFUND`, `EP-REFUND`, `PATCH-001`, or `REPLAY-001`.

## Out Of Scope Confirmed

- No Mini RefundOps business app was built.
- No scenario system was built.
- No ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, or InventoryOps was built.
- No MongoDB MCP integration was added.
- No deployment was performed.
- No auth was added.
- No new Gemini logic was added.
- No frontend redesign was performed.
- No Audit Report was generated.

## Next Phase

PRD 13 - Core Registries + Governance Policy Engine.
