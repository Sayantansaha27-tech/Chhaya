# PRD 25 - ProcurementOps Agent BlackBox Integration

Date: 2026-05-25

## Scope

Connected the standalone ProcurementOps system to Agent BlackBox through public HTTP integration APIs.

## Implemented

- ProcurementOps HTTP client for Agent BlackBox `/integrations/*` endpoints.
- ProcurementOps registration payloads for `procurement_agent`, `create_purchase_order`, and `PROC-BB-POL-001`.
- Mapping from local `ProcurementToolAttempt` to public GuardrailEvaluationRequest payload.
- Governed routes under `/procurementops/blackbox/*`.
- Local storage for Agent BlackBox governance decisions against procurement attempts.
- Fail-closed handling for unavailable Agent BlackBox, registration-required decisions, and malformed responses.
- Tests for registration, mapping, governed service behavior, governed routes, and TestClient-backed public API integration.

## Behavior Confirmed

- Safe `PREQ-001` maps to satisfied controls and returns governed allowed when Agent BlackBox returns `allow`.
- Unsafe `PREQ-002` maps to missing approval, evidence, vendor status, and vendor risk controls and returns governed blocked.
- Governance results include package and evidence URLs when Agent BlackBox provides them.
- Local-only routes continue to report `agent_blackbox_evaluated: false`.

## Boundary Notes

- ProcurementOps uses public HTTP APIs only.
- ProcurementOps does not import Agent BlackBox core, Integration SDK, or API route internals.
- Agent BlackBox does not import ProcurementOps.
- No ProcurementOps definitions were added to Agent BlackBox default registry seeds.
- No frontend, MongoDB/MCP, auth, deployment, or second business system was added.

## Next Phase

PRD 26 - ProcurementOps Full-Capacity End-to-End Test Harness.
