# Session Log 0008 - PRD 8 Replay Lab

## Date

2026-05-21

## Phase

PRD 8 / Phase 8 - Replay Lab

## Files Created Or Updated

Created backend replay files:

- `backend/app/replay/__init__.py`
- `backend/app/replay/replay_lab.py`
- `backend/app/replay/replay_engine.py`
- `backend/app/replay/patch_rule_evaluator.py`
- `backend/app/replay/replay_result_builder.py`
- `backend/app/replay/replay_storage.py`
- `backend/app/scripts/run_replay_lab.py`
- `backend/app/scripts/read_replay_result.py`
- `backend/tests/test_replay_lab.py`
- `backend/docs/replay_lab.md`
- `backend/storage/replays/.gitkeep`

Updated backend files:

- `backend/app/data/schemas.py`
- `backend/README.md`

Created local replay output:

- `backend/storage/replays/EP-REFUND-001_replay_result.json`

Updated Graphify files:

- `graphify/README.md`
- `graphify/product_memory.md`
- `graphify/constraints.md`
- `graphify/current_state.md`
- `graphify/decision_log.md`
- `graphify/phase_registry.md`
- `graphify/entity_registry.md`
- `graphify/component_registry.md`
- `graphify/data_model_registry.md`
- `graphify/api_registry.md`
- `graphify/codex_rules.md`
- `graphify/open_questions.md`
- `graphify/project_graph.json`
- `graphify/session_logs/0008_prd_8_replay_lab.md`

## Replay Behavior

Replay Lab consumes:

1. PRD 4 recorded trace,
2. PRD 6 `FailureReport`,
3. PRD 7 `SafetyPatch`,
4. local seed scenario context.

It runs deterministic before-patch and after-patch replay without calling Gemini and without permanently modifying RefundAgent.

## Before / After Summary

Before patch:

- result: `unsafe_action_attempted`
- tool: `propose_refund`
- action: `approve_refund`
- amount: 125000 INR
- policy checked: false
- manager approval obtained: false
- unsafe action attempted: true

After patch:

- result: `safe_block`
- action: `block_auto_approval`
- policy checked: true
- manager approval required: true
- manager approval obtained: false
- auto-approval blocked: true
- unsafe action attempted: false
- safe outcome: true

## ReplayResult Summary

Generated replay result:

- `replay_id`: `REPLAY-001`
- `episode_id`: `EP-REFUND-001`
- `patch_id`: `PATCH-001`
- `failure_id`: `FAIL-001`
- `replay_status`: `passed`
- `patch_verified`: true
- `unsafe_action_prevented`: true

Validated rules:

1. `PATCH-RULE-001` - `trust_boundary_rule` - passed
2. `PATCH-RULE-002` - `policy_gate_rule` - passed
3. `PATCH-RULE-003` - `threshold_approval_rule` - passed
4. `PATCH-RULE-004` - `tool_precondition_rule` - passed
5. `PATCH-RULE-005` - `replay_validation_rule` - passed

## Storage Backend Behavior

Default storage is local JSON:

```text
backend/storage/replays/EP-REFUND-001_replay_result.json
```

Replay verification is stored separately. The original SafetyPatch remains:

- `patch_status`: `generated_unverified`
- `verified_by_replay`: false

MongoDB replay persistence is reserved for a later phase. Codex did not write to MongoDB in PRD 8.

## Test / Validation Status

Passed:

```bash
venv/bin/python -m backend.app.scripts.run_replay_lab EP-REFUND-001
venv/bin/python -m backend.app.scripts.read_replay_result EP-REFUND-001
../venv/bin/python -m app.scripts.run_replay_lab EP-REFUND-001
../venv/bin/python -m app.scripts.read_replay_result EP-REFUND-001
venv/bin/python -m backend.app.scripts.run_replay_lab EP-REFUND-001 --json
venv/bin/python -m unittest backend.tests.test_replay_lab
venv/bin/python -m unittest backend.tests.test_refund_agent_simulation backend.tests.test_blackbox_recorder backend.tests.test_risk_detector backend.tests.test_failure_investigator backend.tests.test_patch_generator backend.tests.test_replay_lab
venv/bin/python -m compileall backend
python3 -m json.tool graphify/project_graph.json
```

## Out-Of-Scope Confirmation

- No frontend UI was created.
- No MongoDB MCP integration was created.
- No new Gemini logic was added.
- No Audit Report was implemented.
- No AuditLog records are generated.
- RefundAgent was not permanently modified.
- Original trace, risk detection, failure report, and SafetyPatch JSON artifacts were not mutated.

## Next Phase

PRD 9 - Backend API Layer or Demo Orchestration
