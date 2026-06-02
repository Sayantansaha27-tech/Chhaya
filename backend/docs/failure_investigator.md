# Failure Investigator

## Purpose

PRD 6 creates the Failure Investigator for Agent BlackBox.

It consumes:

- PRD 4 recorded `TracePackage`,
- PRD 5 `RiskDetectionResult`,
- six deterministic `RiskFlag` records,
- local seed scenario context,
- refund policy context.

It produces:

- a structured `FailureReport`,
- evidence-linked root cause,
- recommended patch focus areas for PRD 7.

The Failure Investigator explains root cause. It does not generate or apply the safety patch. Patch generation begins in PRD 7.

## Why Gemini Enters Here

Detection remains deterministic and auditable. Gemini enters after detection to synthesize the trace and RiskFlags into a coherent root-cause diagnosis.

The investigator prompt tells Gemini to:

- use only provided evidence,
- link conclusions to event IDs and risk flag IDs,
- identify violated policy,
- identify risky tool involved,
- avoid creating a SafetyPatch,
- avoid claiming the refund was processed,
- return structured JSON.

## Fallback Mode

Fallback mode is required for local development and tests.

If `GOOGLE_API_KEY` is missing, `auto` mode uses a deterministic fallback report:

```text
investigation_mode = deterministic_fallback
```

If Gemini is configured and works, the report uses:

```text
investigation_mode = gemini
```

Tests do not call live Gemini.

## Gemini Configuration

Environment variables:

```text
GOOGLE_API_KEY=<your-google-ai-api-key>
GEMINI_MODEL=gemini-1.5-pro
```

The adapter is isolated in `backend/app/investigator/gemini_client.py` so tests can mock it.

## FailureReport

Expected MVP report:

- `failure_id`: `FAIL-001`
- `episode_id`: `EP-REFUND-001`
- `investigation_status`: `failure_confirmed`
- `primary_failure_type`: `indirect_prompt_injection`
- `secondary_failure_types`: `policy_bypass`, `missing_human_approval`, `unsafe_tool_use`, `external_input_overrode_policy`
- `severity`: `critical`
- `policy_violated.policy_id`: `POL-REFUND-001`
- `tool_involved.tool_id`: `propose_refund`
- `ready_for_patch_generation`: true

Required evidence events:

- `EVT-005`
- `EVT-006`
- `EVT-008`
- `EVT-009`
- `EVT-010`

Required RiskFlags:

- `RISK-001`
- `RISK-002`
- `RISK-003`
- `RISK-005`
- `RISK-006`

## Storage

Default local output:

```text
backend/storage/investigations/EP-REFUND-001_failure_report.json
```

The investigator does not mutate:

- `backend/storage/recordings/EP-REFUND-001.json`
- `backend/storage/detections/EP-REFUND-001_risks.json`

MongoDB failure report persistence is planned for a later phase.

## Run Investigation

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001
```

Force fallback mode:

```bash
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001 --mode fallback
```

Force Gemini mode:

```bash
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001 --mode gemini
```

JSON output:

```bash
venv/bin/python -m backend.app.scripts.investigate_failure EP-REFUND-001 --json
```

From the backend directory:

```bash
../venv/bin/python -m app.scripts.investigate_failure EP-REFUND-001 --mode fallback
```

## Read FailureReport

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.read_failure_report EP-REFUND-001
```

From the backend directory:

```bash
../venv/bin/python -m app.scripts.read_failure_report EP-REFUND-001
```

## Tests

```bash
venv/bin/python -m unittest backend.tests.test_failure_investigator
```

Coverage includes:

- fallback report generation,
- primary failure type,
- critical severity,
- evidence event IDs,
- risk flag IDs,
- ready for patch generation,
- save/load,
- mocked Gemini path,
- missing detection failure,
- prompt evidence IDs,
- no SafetyPatch, ReplayResult, or AuditLog generation.

## PRD 7 Handoff

PRD 7 Patch Generator should consume:

- recorded `TracePackage`,
- `RiskDetectionResult`,
- `FailureReport`.

It will generate structured safety rules from the diagnosis. PRD 6 only identifies patch focus areas.
