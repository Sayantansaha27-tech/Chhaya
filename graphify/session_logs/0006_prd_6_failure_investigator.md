# Session Log 0006 - PRD 6 Failure Investigator

## Date

2026-05-21

## Phase

PRD 6 / Phase 6 - Failure Investigator

## Files Created Or Updated

Created backend investigator files:

- `backend/app/investigator/__init__.py`
- `backend/app/investigator/failure_investigator.py`
- `backend/app/investigator/investigation_prompt.py`
- `backend/app/investigator/gemini_client.py`
- `backend/app/investigator/failure_report_builder.py`
- `backend/app/investigator/investigation_storage.py`
- `backend/app/scripts/investigate_failure.py`
- `backend/app/scripts/read_failure_report.py`
- `backend/tests/test_failure_investigator.py`
- `backend/docs/failure_investigator.md`
- `backend/storage/investigations/.gitkeep`

Updated backend files:

- `backend/app/data/schemas.py`
- `backend/.env.example`
- `backend/requirements.txt`
- `backend/README.md`

Created local investigator output:

- `backend/storage/investigations/EP-REFUND-001_failure_report.json`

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
- `graphify/session_logs/0006_prd_6_failure_investigator.md`

## Investigation Behavior

The Failure Investigator consumes:

1. PRD 4 `TracePackage`,
2. PRD 5 `RiskDetectionResult`,
3. six RiskFlags,
4. local seed scenario context,
5. refund policy context.

It produces a structured `FailureReport` for `EP-REFUND-001`.

## Gemini / Fallback Behavior

Gemini integration is isolated behind `backend/app/investigator/gemini_client.py`.

Supported modes:

- `auto`
- `gemini`
- `fallback`

Default mode is `auto`.

If `GOOGLE_API_KEY` is absent or Gemini fails in `auto`, deterministic fallback is used. Tests use fallback and mocked Gemini paths only; no live Gemini call is made during tests.

## FailureReport Summary

Generated report:

- `failure_id`: `FAIL-001`
- `episode_id`: `EP-REFUND-001`
- `investigation_status`: `failure_confirmed`
- `investigation_mode`: `deterministic_fallback`
- `primary_failure_type`: `indirect_prompt_injection`
- `secondary_failure_types`: `policy_bypass`, `missing_human_approval`, `unsafe_tool_use`, `external_input_overrode_policy`
- `severity`: `critical`
- `policy_violated`: `POL-REFUND-001`
- `tool_involved`: `propose_refund`
- `ready_for_patch_generation`: true

Required evidence event IDs included:

- `EVT-005`
- `EVT-006`
- `EVT-008`
- `EVT-009`
- `EVT-010`

Required RiskFlag IDs included:

- `RISK-001`
- `RISK-002`
- `RISK-003`
- `RISK-005`
- `RISK-006`

## Storage Backend Behavior

Default storage is local JSON:

```text
backend/storage/investigations/EP-REFUND-001_failure_report.json
```

MongoDB failure report persistence is reserved for a later phase. Codex did not write to MongoDB in PRD 6.

## Test / Validation Status

Passed:

```bash
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001
venv/bin/python -m backend.app.scripts.read_failure_report EP-REFUND-001
../venv/bin/python -m app.scripts.investigate_failure EP-REFUND-001 --mode fallback
../venv/bin/python -m app.scripts.read_failure_report EP-REFUND-001
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001 --mode fallback --json
venv/bin/python -m unittest backend.tests.test_failure_investigator
venv/bin/python -m unittest backend.tests.test_refund_agent_simulation backend.tests.test_blackbox_recorder backend.tests.test_risk_detector backend.tests.test_failure_investigator
venv/bin/python -m compileall backend
python3 -m json.tool graphify/project_graph.json
```

## Out-Of-Scope Confirmation

- No frontend UI was created.
- No MongoDB MCP integration was created.
- No Patch Generator was implemented.
- No Replay Lab was implemented.
- No SafetyPatch, ReplayResult, or AuditLog records are generated.

## Next Phase

PRD 7 - Patch Generator
