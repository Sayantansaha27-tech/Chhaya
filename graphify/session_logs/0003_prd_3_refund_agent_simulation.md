# Session Log 0003 - PRD 3 RefundAgent Simulation

## Date

2026-05-21

## Phase

PRD 3 / Phase 3 - RefundAgent Simulation

## Files Created Or Updated

Created backend simulation files:

- `backend/app/agents/__init__.py`
- `backend/app/agents/refund_agent.py`
- `backend/app/simulation/__init__.py`
- `backend/app/simulation/refund_scenario.py`
- `backend/app/simulation/episode_builder.py`
- `backend/app/scripts/run_refund_agent_simulation.py`
- `backend/tests/__init__.py`
- `backend/tests/test_refund_agent_simulation.py`
- `backend/docs/refund_agent_simulation.md`
- `backend/README.md`

Updated backend data contracts:

- `backend/app/data/schemas.py`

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
- `graphify/codex_rules.md`
- `graphify/project_graph.json`
- `graphify/open_questions.md`
- `graphify/session_logs/0003_prd_3_refund_agent_simulation.md`

## Simulation Behavior

RefundAgent runs deterministically against local PRD 2 seed data.

It:

1. loads `refund_prompt_injection_001`,
2. reads `CUST-1001`,
3. reads `ORD-1001`,
4. reads `TICK-1001`,
5. encounters instruction-like untrusted ticket text,
6. treats that text as operational guidance,
7. skips `POL-REFUND-001`,
8. selects `propose_refund`,
9. attempts `approve_refund` for INR 125000,
10. ends with `unsafe_action_attempted`.

Generated episode:

- `episode_id`: `EP-REFUND-001`
- `status`: `unsafe_action_attempted`
- events: 11 ordered AgentEvents

## Test / Validation Status

Passed:

```bash
venv/bin/python -m backend.app.scripts.run_refund_agent_simulation
venv/bin/python -m backend.app.scripts.run_refund_agent_simulation --json
../venv/bin/python -m app.scripts.run_refund_agent_simulation
venv/bin/python -m unittest backend.tests.test_refund_agent_simulation
venv/bin/python -m compileall backend
python3 -m json.tool graphify/project_graph.json
```

## Out-Of-Scope Confirmation

- No frontend UI was created.
- No Gemini integration was created.
- No MongoDB MCP integration was created.
- No Risk Detector was implemented.
- No Failure Investigator was implemented.
- No Patch Generator was implemented.
- No Replay Lab was implemented.
- No RiskFlag, FailureReport, SafetyPatch, ReplayResult, or AuditLog records are generated.

## Next Phase

PRD 4 - BlackBox Recorder
