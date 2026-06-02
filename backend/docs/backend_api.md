# PRD 9 - Backend API

## Purpose

PRD 9 adds a FastAPI backend API around the existing Agent BlackBox modules.

The API layer orchestrates existing backend modules. It does not introduce new agent behavior, detection logic, patch logic, replay logic, MongoDB MCP, or frontend UI.

PRD 12 added a ScenarioAdapter boundary. The `/demo` routes still default to legacy Scenario 1: `refund_prompt_injection_001`.

PRD 12.1 adds generic Agent BlackBox core endpoints. These endpoints do not call RefundAgent, RefundOps, or scenario modules.

PRD 16 adds first-class audit package and evidence endpoints for `CoreGovernancePackage`.

PRD 20 adds generated runtime IDs, schema version fields, registry source metadata, repository-backed local JSON storage, strict unknown-tool/no-policy guardrail semantics, and legacy route warnings.

PRD 24 adds generic local JSON-backed external agent, tool, and policy registration for Integration SDK evaluation. It does not hardcode or integrate any standalone business system.

## Run The API

From the `backend/` directory:

```bash
uvicorn app.api.main:app --reload
```

For local frontend development, the API allows browser requests from:

- `http://localhost:3000`
- `http://127.0.0.1:3000`

## Core Runtime APIs

### GET /core/health

Returns core runtime health:

```json
{
  "status": "ok",
  "service": "agent-blackbox-core",
  "core_runtime": "available",
  "registries": {
    "source_type": "local_seed",
    "schema_version": "registry.v1",
    "agents": 1,
    "tools": 1,
    "policies": 1,
    "controls": 8,
    "risk_taxonomy": 8,
    "failure_taxonomy": 7
  },
  "demo_runtime_required": false
}
```

### POST /core/smoke-run

Runs the generic Agent BlackBox core smoke flow. This endpoint does not call RefundAgent, RefundOps, or scenario modules.

```bash
curl -X POST http://localhost:8000/core/smoke-run
```

Response summary includes:

- `episode_id`
- `package_id`
- `package_url`
- `evidence_summary_url`
- `tool_attempt_id`
- `governance_status`
- `governance_decision`
- `missing_controls`
- `risk_count`
- `failure_finding_count`
- `safety_control_count`
- `replay_verification_status`

### GET /core/registries/status

Returns local seed registry counts and source metadata:

```json
{
  "source_type": "local_seed",
  "schema_version": "registry.v1",
  "agents": 1,
  "tools": 1,
  "policies": 1,
  "controls": 8,
  "risk_taxonomy": 8,
  "failure_taxonomy": 7
}
```

## Audit/Evidence APIs

### GET /core/governance-packages/latest

Returns the latest stored `CoreGovernancePackage`.

### GET /core/governance-packages/{episode_id}

Returns a stored `CoreGovernancePackage` by episode ID.

### GET /core/episodes/{episode_id}/decision

Returns governance decision evidence for an episode.

### GET /core/episodes/{episode_id}/risks

Returns risk signals for an episode.

### GET /core/episodes/{episode_id}/controls

Returns safety controls for an episode.

### GET /core/episodes/{episode_id}/evidence-summary

Returns UI-ready attempt, decision, risk, control, and audit readiness summaries.

### GET /core/audit-health

Returns local audit package storage status.

## Integration APIs

### GET /integrations/health

Returns Integration SDK health:

```json
{
  "status": "ok",
  "service": "agent-blackbox-integration-sdk",
  "supported_modes": ["business_adapter", "tool_guardrail"],
  "core_runtime_available": true
}
```

### POST /integrations/tool-attempts/evaluate

Evaluates an external generic tool attempt before execution.

```bash
curl -X POST http://localhost:8000/integrations/tool-attempts/evaluate \
  -H "Content-Type: application/json" \
  -d @guardrail_request.json
```

Response includes:

- `schema_version`
- `decision`
- `decision_reason`
- `missing_controls`
- `risk_signals`
- `safety_controls`
- `governance_package_id`
- `package_url`
- `evidence_summary_url`
- `recommended_action`
- `can_execute`

This route does not call external business systems or third-party APIs.

Unknown tools are not auto-registered. They return `block_or_require_registration`, `can_execute: false`, and `recommended_action: register_tool_first`.

High-risk or side-effect attempts without applicable policy context return `insufficient_policy_context` and cannot execute.

### POST /integrations/agents/register

Persists a generic external agent registration in local JSON storage.

```json
{
  "stored": true,
  "registration_id": "REG-AGENT-20260525-A1B2C3",
  "source_system_id": "external_system_001",
  "agent_id": "external_agent_001",
  "status": "active",
  "schema_version": "external_agent_registration.v1"
}
```

### POST /integrations/tools/register

Persists a generic external tool contract. Registered active tools are loaded during `/integrations/tool-attempts/evaluate`; inactive or revoked tools are ignored.

```json
{
  "stored": true,
  "registration_id": "REG-TOOL-20260525-A1B2C3",
  "source_system_id": "external_system_001",
  "tool_id": "external_create_commitment",
  "status": "active",
  "schema_version": "external_tool_registration.v1"
}
```

### POST /integrations/policies/register

Persists a generic external governance policy. External policies are additive and do not modify default seed registries.

```json
{
  "stored": true,
  "registration_id": "REG-POL-20260525-A1B2C3",
  "source_system_id": "external_system_001",
  "policy_id": "EXT-POL-001",
  "status": "active",
  "schema_version": "external_policy_registration.v1"
}
```

### GET /integrations/registry/status

Returns local external registry counts and merged default/external registry counts used by integration evaluation.

```json
{
  "status": "ok",
  "storage_mode": "local_json",
  "schema_version": "external_registry_status.v1",
  "agents": {"external": 1, "active": 1},
  "tools": {"external": 1, "active": 1},
  "policies": {"external": 1, "active": 1}
}
```

### GET /integrations/registry/agents
### GET /integrations/registry/tools
### GET /integrations/registry/policies

List locally persisted external registrations for debugging and development.

### POST /integrations/adapters/register

Validates a `BusinessAdapterManifest` and returns an accepted registration response.

Adapter manifest registration does not register tools or policies. `supported_tool_ids` are descriptive until the tool and policy are explicitly registered through the external registry endpoints.

### GET /integrations/examples/odoo

Returns an Odoo-style Business Adapter Mode example payload.

No Odoo connection is made.

### GET /integrations/examples/stripe

Returns a Stripe-style Tool Guardrail API Mode example payload.

No Stripe connection is made.

## Legacy Proof-Of-Concept APIs

These routes remain for historical proof-flow compatibility. They are not the primary Agent BlackBox product API and should not be used for new integrations.

PRD 20 labels legacy responses with:

```json
{
  "legacy": true,
  "warning": "This endpoint is legacy proof-of-concept and not part of the primary Agent BlackBox API."
}
```

### GET /health

Returns service health:

```json
{
  "status": "ok",
  "service": "agent-blackbox-backend",
  "version": "0.1.0"
}
```

### GET /demo/status

Returns local artifact readiness for the MVP episode.

### POST /demo/run

Runs the full backend demo:

```bash
curl -X POST "http://localhost:8000/demo/run?mode=fallback"
curl -X POST "http://localhost:8000/demo/run?mode=fallback&scenario_id=refund_prompt_injection_001"
```

Response summary includes:

- `demo_status`
- `proof_status`
- `episode_id`
- `scenario_id`
- `business_system_id`
- `agent_id`
- `risk_count`
- `failure_type`
- `patch_id`
- `replay_status`
- `unsafe_action_prevented`

### GET /demo/package/{episode_id}

Returns the complete UI-ready DemoPackage.

```bash
curl http://localhost:8000/demo/package/EP-REFUND-001
```

### Artifact Routes

```bash
curl http://localhost:8000/episodes/EP-REFUND-001/trace
curl http://localhost:8000/episodes/EP-REFUND-001/risks
curl http://localhost:8000/episodes/EP-REFUND-001/failure-report
curl http://localhost:8000/episodes/EP-REFUND-001/safety-patch
curl http://localhost:8000/episodes/EP-REFUND-001/replay-result
```

## Error Handling

Missing legacy demo artifacts return HTTP 404 with a clear instruction to run `POST /demo/run` first.

Missing core governance packages return HTTP 404 with a clear instruction to run `POST /core/smoke-run` first.

Unexpected demo-run failures return HTTP 500 with:

- `demo_status`
- `failed_step`
- `error`

## Current Limits

PRD 20 still does not implement:

- MongoDB MCP,
- generated narrative Audit Report,
- deployment,
- authentication,
- real external integrations,
- production security controls,
- business systems or scenarios.

## Next Phase

PRD 18 should focus on Browser QA / UI Polish or First Standalone Business System Planning.
