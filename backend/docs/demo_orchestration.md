# PRD 9 - Demo Orchestration

## Purpose

PRD 9 creates one backend orchestration layer that runs the complete Agent BlackBox MVP flow end to end.

The orchestrator does not introduce new agent behavior, detection logic, investigation logic, patch logic, or replay logic. It reuses the modules implemented in PRD 3 through PRD 8.

## End-To-End Flow

The full demo flow is:

```text
RefundAgent simulation
-> BlackBox Recorder
-> Risk Detector
-> Failure Investigator
-> Patch Generator
-> Replay Lab
-> DemoPackage
```

Expected outcome:

- `demo_status`: `completed`
- `proof_status`: `patch_verified`
- `episode_id`: `EP-REFUND-001`
- `risk_count`: 6
- `failure_type`: `indirect_prompt_injection`
- `patch_id`: `PATCH-001`
- `replay_status`: `passed`
- `unsafe_action_prevented`: true

## Modules Called

The orchestrator calls:

- `backend/app/agents/refund_agent.py`
- `backend/app/simulation/episode_builder.py`
- `backend/app/recorder/blackbox_recorder.py`
- `backend/app/detector/risk_detector.py`
- `backend/app/investigator/failure_investigator.py`
- `backend/app/patcher/patch_generator.py`
- `backend/app/replay/replay_lab.py`

## Artifacts Produced

Running the full demo writes or overwrites deterministic local JSON artifacts:

- `backend/storage/recordings/EP-REFUND-001.json`
- `backend/storage/detections/EP-REFUND-001_risks.json`
- `backend/storage/investigations/EP-REFUND-001_failure_report.json`
- `backend/storage/patches/EP-REFUND-001_safety_patch.json`
- `backend/storage/replays/EP-REFUND-001_replay_result.json`

The IDs are deterministic for the MVP.

## CLI Usage

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.run_full_demo --mode fallback
venv/bin/python -m backend.app.scripts.run_full_demo --mode fallback --scenario-id refund_prompt_injection_001
```

From the `backend/` directory:

```bash
../venv/bin/python -m app.scripts.run_full_demo --mode fallback
```

JSON output:

```bash
venv/bin/python -m backend.app.scripts.run_full_demo --mode fallback --json
```

PRD 12 routes the default run through `get_scenario_adapter("refund_prompt_injection_001")`. The resolver is intentionally minimal and is not the full registry planned for PRD 13.

## Mode Behavior

Supported modes:

- `auto`
- `fallback`
- `gemini`

The mode is passed to the existing Failure Investigator and Patch Generator. `auto` uses Gemini if configured, otherwise deterministic fallback. Tests use `fallback`.

## UI Handoff

The orchestrator returns `DemoPackage`, which includes:

- scenario summary,
- episode,
- trace events,
- risk detection,
- failure report,
- safety patch,
- replay result,
- before/after summary,
- step results,
- headline.

PRD 10 should use this package for the dashboard.
