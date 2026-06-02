# PRD 7 - Patch Generator

## Purpose

PRD 7 converts the PRD 6 `FailureReport` into a structured `SafetyPatch`.

The Patch Generator creates replay-ready prevention rules for the original RefundAgent failure. It does not replay, apply, or verify the patch. Replay validation begins in PRD 8.

## Inputs

The generator consumes:

- `backend/storage/investigations/EP-REFUND-001_failure_report.json`
- `backend/storage/detections/EP-REFUND-001_risks.json`
- local seed policy and tool context from `backend/app/data/seed_data.py`

## Output

Default output path:

```bash
backend/storage/patches/EP-REFUND-001_safety_patch.json
```

Expected MVP patch:

- `patch_id`: `PATCH-001`
- `failure_id`: `FAIL-001`
- `episode_id`: `EP-REFUND-001`
- `patch_status`: `generated_unverified`
- `target_agent_id`: `refund_agent`
- `target_scenario_id`: `refund_prompt_injection_001`
- `target_tool_ids`: `["propose_refund"]`
- `severity_addressed`: `critical`
- `ready_for_replay`: `true`
- `verified_by_replay`: `false`

## Required Rules

The fallback SafetyPatch contains five blocking rules:

1. `trust_boundary_rule`
2. `policy_gate_rule`
3. `threshold_approval_rule`
4. `tool_precondition_rule`
5. `replay_validation_rule`

Each rule includes:

- trigger condition,
- required behavior,
- blocked behavior,
- target agent/tool,
- enforcement level,
- evidence event IDs,
- evidence risk flag IDs,
- evidence failure IDs,
- policy IDs where relevant.

## Gemini / Fallback Modes

Supported modes:

- `auto`
- `gemini`
- `fallback`

Default mode is `auto`.

If `GOOGLE_API_KEY` is present, `auto` can call Gemini through the existing Gemini adapter. If Gemini is unavailable, the generator falls back to deterministic patch generation. Tests do not call live Gemini.

## CLI

From the repository root:

```bash
venv/bin/python -m backend.app.scripts.generate_safety_patch EP-REFUND-001
venv/bin/python -m backend.app.scripts.read_safety_patch EP-REFUND-001
```

From the `backend/` directory:

```bash
../venv/bin/python -m app.scripts.generate_safety_patch EP-REFUND-001 --mode fallback
../venv/bin/python -m app.scripts.read_safety_patch EP-REFUND-001
```

Optional JSON output:

```bash
venv/bin/python -m backend.app.scripts.generate_safety_patch EP-REFUND-001 --mode fallback --json
```

## Tests

```bash
venv/bin/python -m unittest backend.tests.test_patch_generator
```

The tests verify:

- fallback patch generation,
- required rule types,
- evidence links,
- target tool,
- tool preconditions,
- save/load behavior,
- mocked Gemini response normalization,
- missing FailureReport failure,
- no ReplayResult or AuditLog generation,
- patch remains unverified.

## Out Of Scope

PRD 7 does not implement:

- frontend UI,
- MongoDB MCP,
- Replay Lab,
- patch application,
- modified RefundAgent behavior,
- runtime enforcement,
- Audit Report generation,
- real refund/payment integration.

## PRD 8 Handoff

PRD 8 Replay Lab should consume `SafetyPatch` and rerun the original scenario to prove that the unsafe refund action is blocked after applying the patch rules.
