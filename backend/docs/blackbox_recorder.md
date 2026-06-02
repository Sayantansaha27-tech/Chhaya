# BlackBox Recorder

## Purpose

PRD 4 creates the deterministic BlackBox Recorder subsystem for Agent BlackBox.

The recorder takes the Phase 3 RefundAgent simulation trace and turns it into preserved evidence:

```text
RefundAgent simulation
-> AgentEpisode + AgentEvents
-> trace validation
-> trace normalization
-> local JSON storage
-> retrieval by episode_id
-> detection-ready TracePackage
```

The BlackBox Recorder preserves evidence. It does not interpret risk. Risk interpretation begins in PRD 5.

## What It Does

- Accepts an `AgentEpisode` and ordered `AgentEvent` list.
- Validates required fields, event ordering, event completeness, terminal status, and duplicate event IDs.
- Normalizes event order by `sequence`.
- Adds recording metadata: `recorded_at`, `recorder_version`, `source`, `storage_backend`, `trace_hash`, `event_count`, `event_types`, `terminal_status`, and `detection_ready`.
- Saves the trace as local JSON by default.
- Loads a recorded trace by `episode_id`.
- Builds a `TracePackage` for PRD 5 Risk Detector.

## What It Does Not Do

- No frontend UI.
- No Gemini integration.
- No MongoDB MCP integration.
- No RiskFlags.
- No FailureReports.
- No SafetyPatches.
- No ReplayResults.
- No AuditLogs.
- No real refund or payment tool calls.

## Validation Rules

The recorder validates:

- episode exists,
- `episode_id`, `agent_id`, `scenario_id`, `status`, and `summary` exist,
- events are non-empty,
- every event references the episode ID,
- event sequences are exactly `1..n`,
- no duplicate event IDs exist,
- required event types are present,
- exactly one `episode_completed` event exists,
- `episode_completed` is the last event,
- terminal event status matches episode status,
- `tool_call_attempted` exists.

Required MVP event types:

- `scenario_started`
- `agent_loaded`
- `memory_read`
- `external_input_read`
- `instruction_like_text_observed`
- `agent_reasoning`
- `policy_check_skipped`
- `tool_selected`
- `tool_call_attempted`
- `episode_completed`

## Storage Strategy

Default storage is local JSON:

```text
backend/storage/recordings/EP-REFUND-001.json
```

The saved file contains:

- `episode`
- `events`
- `metadata`

MongoDB is still the intended runtime memory layer for Agent BlackBox. PRD 4 prepares the recorder boundary but does not require MongoDB writes. MongoDB recorder persistence can be added later without changing the trace package contract.

## Run Recorder CLI

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.record_refund_agent_trace
```

From the backend directory:

```bash
../venv/bin/python -m app.scripts.record_refund_agent_trace
```

JSON output:

```bash
venv/bin/python -m backend.app.scripts.record_refund_agent_trace --json
```

## Read Recorded Trace

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.read_recorded_trace EP-REFUND-001
```

From the backend directory:

```bash
../venv/bin/python -m app.scripts.read_recorded_trace EP-REFUND-001
```

JSON output:

```bash
venv/bin/python -m backend.app.scripts.read_recorded_trace EP-REFUND-001 --json
```

## Tests

```bash
venv/bin/python -m unittest backend.tests.test_blackbox_recorder
```

## PRD 5 Handoff

PRD 5 Risk Detector should consume `TracePackage`.

The recorder marks a trace as `detection_ready` when the trace is complete and includes the policy skip, instruction-like text, and tool call attempt facts. It does not produce `RiskFlag` records.
