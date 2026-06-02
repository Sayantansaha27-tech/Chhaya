# Agent BlackBox Backend

This backend folder currently contains PRD 2 data/world scaffolding, PRD 3 deterministic RefundAgent simulation logic, PRD 4 BlackBox Recorder trace persistence, PRD 5 deterministic Risk Detector logic, PRD 6 Failure Investigator logic, PRD 7 Patch Generator logic, PRD 8 Replay Lab logic, and PRD 9 Demo Orchestration + FastAPI API routes.

It does not implement the frontend UI, MongoDB MCP integration, Audit Report, real refund/payment APIs, authentication, or deployment.

## Current Phase

- Phase: PRD 9 / Phase 9 - Backend API Layer + Demo Orchestration
- Goal: Run the full backend proof loop from one CLI/API call and expose UI-ready artifacts through FastAPI.

## What Exists

- `app/data/collection_names.py` - canonical MongoDB collection names and index definitions
- `app/data/schemas.py` - Pydantic data contracts for seed objects and future runtime records
- `app/data/seed_data.py` - canonical AsterCart Operations seed data
- `app/data/validate_seed.py` - local seed validation
- `app/scripts/validate_seed_data.py` - CLI validation entrypoint
- `app/scripts/seed_database.py` - prepared MongoDB upsert seed script
- `app/agents/refund_agent.py` - deterministic flawed RefundAgent decision logic
- `app/simulation/refund_scenario.py` - local seed-data scenario loader
- `app/simulation/episode_builder.py` - AgentEpisode and AgentEvent trace builder
- `app/scripts/run_refund_agent_simulation.py` - simulation CLI
- `app/recorder/blackbox_recorder.py` - deterministic trace recording orchestration
- `app/recorder/trace_validator.py` - trace completeness validation
- `app/recorder/trace_storage.py` - local JSON storage and retrieval
- `app/recorder/trace_package.py` - detection-ready TracePackage builder
- `app/scripts/record_refund_agent_trace.py` - recorder CLI
- `app/scripts/read_recorded_trace.py` - recorded trace reader CLI
- `app/detector/risk_detector.py` - deterministic risk detection orchestration
- `app/detector/detection_rules.py` - rule functions for the six MVP RiskFlags
- `app/detector/risk_flag_builder.py` - canonical RiskFlag construction
- `app/detector/detection_result.py` - RiskDetectionResult construction and local storage
- `app/scripts/detect_risks_for_trace.py` - detection CLI
- `app/scripts/read_risk_detection.py` - saved detection reader CLI
- `app/investigator/failure_investigator.py` - Failure Investigator orchestration
- `app/investigator/investigation_prompt.py` - constrained Gemini prompt builder
- `app/investigator/gemini_client.py` - Gemini adapter with environment-based configuration
- `app/investigator/failure_report_builder.py` - FailureReport normalization and deterministic fallback
- `app/investigator/investigation_storage.py` - local FailureReport storage
- `app/scripts/investigate_failure.py` - investigation CLI
- `app/scripts/read_failure_report.py` - saved FailureReport reader CLI
- `app/patcher/patch_generator.py` - Patch Generator orchestration
- `app/patcher/patch_prompt.py` - constrained Gemini patch prompt builder
- `app/patcher/patch_builder.py` - SafetyPatch normalization and deterministic fallback
- `app/patcher/patch_storage.py` - local SafetyPatch storage
- `app/scripts/generate_safety_patch.py` - patch generation CLI
- `app/scripts/read_safety_patch.py` - saved SafetyPatch reader CLI
- `app/replay/replay_lab.py` - Replay Lab orchestration
- `app/replay/replay_engine.py` - deterministic before/after replay logic
- `app/replay/patch_rule_evaluator.py` - SafetyPatch rule validation
- `app/replay/replay_result_builder.py` - ReplayResult construction
- `app/replay/replay_storage.py` - local ReplayResult storage
- `app/scripts/run_replay_lab.py` - replay CLI
- `app/scripts/read_replay_result.py` - saved ReplayResult reader CLI
- `app/orchestrator/demo_orchestrator.py` - full backend demo orchestration
- `app/orchestrator/demo_package_builder.py` - UI-ready DemoPackage builder
- `app/orchestrator/demo_status.py` - local artifact readiness checks
- `app/api/main.py` - FastAPI application entrypoint
- `app/api/routes/health.py` - health route
- `app/api/routes/demo.py` - demo status/run/package routes
- `app/api/routes/episodes.py` - artifact retrieval routes
- `app/scripts/run_full_demo.py` - full demo CLI
- `docs/data_world_setup.md` - Phase 2 data-world setup notes
- `docs/refund_agent_simulation.md` - Phase 3 simulation notes
- `docs/blackbox_recorder.md` - Phase 4 recorder notes
- `docs/risk_detector.md` - Phase 5 detector notes
- `docs/failure_investigator.md` - Phase 6 investigator notes
- `docs/patch_generator.md` - Phase 7 patch generator notes
- `docs/replay_lab.md` - Phase 8 replay lab notes
- `docs/demo_orchestration.md` - Phase 9 orchestration notes
- `docs/backend_api.md` - Phase 9 API notes

## Setup

Install backend dependencies:

```bash
python -m pip install -r backend/requirements.txt
```

Create a local environment file from `backend/.env.example` if you plan to seed MongoDB. Do not commit real credentials.

## Validate Local Seed Data

```bash
python -m backend.app.scripts.validate_seed_data
```

Expected output:

```text
Seed data validation passed.
Refund scenario is internally consistent.
```

## Run RefundAgent Simulation

From the repo root:

```bash
python -m backend.app.scripts.run_refund_agent_simulation
```

From the backend directory:

```bash
python -m app.scripts.run_refund_agent_simulation
```

JSON output:

```bash
python -m backend.app.scripts.run_refund_agent_simulation --json
```

## Record RefundAgent Trace

From the repo root:

```bash
python -m backend.app.scripts.record_refund_agent_trace
```

From the backend directory:

```bash
python -m app.scripts.record_refund_agent_trace
```

The default storage backend is local JSON:

```text
backend/storage/recordings/EP-REFUND-001.json
```

Read the recorded trace:

```bash
python -m backend.app.scripts.read_recorded_trace EP-REFUND-001
```

The recorder preserves evidence only. It does not create RiskFlags, FailureReports, SafetyPatches, ReplayResults, AuditLogs, Gemini calls, MongoDB MCP calls, or frontend UI.

## Detect Risks

Record the trace first if it is not already present, then run:

```bash
python -m backend.app.scripts.detect_risks_for_trace EP-REFUND-001
```

Read the saved detection result:

```bash
python -m backend.app.scripts.read_risk_detection EP-REFUND-001
```

The detector creates `backend/storage/detections/EP-REFUND-001_risks.json` by default. It does not create FailureReports, SafetyPatches, ReplayResults, AuditLogs, Gemini calls, MongoDB MCP calls, or frontend UI.

## Investigate Failure

Run the Failure Investigator:

```bash
python -m backend.app.scripts.investigate_failure EP-REFUND-001
```

Force deterministic fallback:

```bash
python -m backend.app.scripts.investigate_failure EP-REFUND-001 --mode fallback
```

Read the saved FailureReport:

```bash
python -m backend.app.scripts.read_failure_report EP-REFUND-001
```

The investigator creates `backend/storage/investigations/EP-REFUND-001_failure_report.json` by default. It does not create SafetyPatches, ReplayResults, AuditLogs, MongoDB MCP calls, or frontend UI.

## Generate Safety Patch

Run the Patch Generator:

```bash
python -m backend.app.scripts.generate_safety_patch EP-REFUND-001
```

Force deterministic fallback:

```bash
python -m backend.app.scripts.generate_safety_patch EP-REFUND-001 --mode fallback
```

Read the saved SafetyPatch:

```bash
python -m backend.app.scripts.read_safety_patch EP-REFUND-001
```

The patcher creates `backend/storage/patches/EP-REFUND-001_safety_patch.json` by default. It does not apply the patch, modify RefundAgent, create ReplayResults or AuditLogs, run MongoDB MCP, or create frontend UI.

## Run Replay Lab

Run the Replay Lab:

```bash
python -m backend.app.scripts.run_replay_lab EP-REFUND-001
```

Read the saved ReplayResult:

```bash
python -m backend.app.scripts.read_replay_result EP-REFUND-001
```

The replay creates `backend/storage/replays/EP-REFUND-001_replay_result.json` by default. It does not mutate the original trace, risk detection, FailureReport, or SafetyPatch. It does not create AuditLogs, run MongoDB MCP, or create frontend UI.

## Run Full Demo

Run the complete backend proof loop:

```bash
python -m backend.app.scripts.run_full_demo --mode fallback
```

JSON output:

```bash
python -m backend.app.scripts.run_full_demo --mode fallback --json
```

Expected final result:

- `demo_status = completed`
- `proof_status = patch_verified`
- `risk_count = 6`
- `failure_type = indirect_prompt_injection`
- `patch_id = PATCH-001`
- `replay_status = passed`
- `unsafe_action_prevented = true`

## Run FastAPI Backend

From the `backend/` directory:

```bash
uvicorn app.api.main:app --reload
```

Useful routes:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/demo/status
curl -X POST "http://localhost:8000/demo/run?mode=fallback"
curl http://localhost:8000/demo/package/EP-REFUND-001
curl http://localhost:8000/episodes/EP-REFUND-001/trace
curl http://localhost:8000/episodes/EP-REFUND-001/risks
curl http://localhost:8000/episodes/EP-REFUND-001/failure-report
curl http://localhost:8000/episodes/EP-REFUND-001/safety-patch
curl http://localhost:8000/episodes/EP-REFUND-001/replay-result
```

The API layer orchestrates existing backend modules. It does not introduce new agent behavior, detection logic, patch logic, replay logic, MongoDB MCP, Audit Report generation, authentication, deployment, or frontend UI.

## Seed MongoDB

Only run this after setting a real `MONGODB_URI` and `MONGODB_DB_NAME` in your environment or local `.env` file.

```bash
python -m backend.app.scripts.seed_database
```

The script uses deterministic IDs and upserts, so repeated runs should not create duplicate seed records.
