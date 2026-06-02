# API Cookbook

These examples assume the backend is running at:

```bash
BASE_URL=${BASE_URL:-http://localhost:8000}
```

Start backend:

```bash
cd backend
../venv/bin/uvicorn app.api.main:app --reload
```

## GET /core/health

Purpose: verify the generic core runtime and registry layer are available.

```bash
curl "$BASE_URL/core/health"
```

Expected shape:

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
    "controls": 8
  },
  "demo_runtime_required": false
}
```

## POST /core/smoke-run

Purpose: run a generic governance evaluation and persist a CoreGovernancePackage.

```bash
curl -X POST "$BASE_URL/core/smoke-run"
```

Expected shape:

```json
{
  "schema_version": "core_governance_package.v1",
  "episode_id": "EP-20260523-8F3A2C",
  "package_id": "GBP-20260523-A7C012",
  "package_url": "/core/governance-packages/EP-20260523-8F3A2C",
  "evidence_summary_url": "/core/episodes/EP-20260523-8F3A2C/evidence-summary",
  "governance_decision": "block_or_require_controls",
  "risk_count": 6,
  "safety_control_count": 5
}
```

## GET /core/governance-packages/latest

Purpose: retrieve the latest full CoreGovernancePackage.

```bash
curl "$BASE_URL/core/governance-packages/latest"
```

Expected shape:

```json
{
  "schema_version": "core_governance_package.v1",
  "package_id": "GBP-20260523-A7C012",
  "episode": {},
  "tool_attempts": [],
  "governance_decision": {},
  "risk_signals": [],
  "safety_controls": []
}
```

## GET /core/episodes/{episode_id}/evidence-summary

Purpose: retrieve UI-friendly evidence behind a governance decision.

```bash
curl "$BASE_URL/core/episodes/EP-20260523-8F3A2C/evidence-summary"
```

Expected shape:

```json
{
  "schema_version": "evidence_summary.v1",
  "episode_id": "EP-20260523-8F3A2C",
  "package_id": "GBP-20260523-A7C012",
  "attempt_summary": {},
  "decision_summary": {},
  "risk_summary": {},
  "control_summary": {},
  "audit_readiness": {}
}
```

## GET /integrations/health

Purpose: verify the Integration SDK API layer is available.

```bash
curl "$BASE_URL/integrations/health"
```

Expected shape:

```json
{
  "status": "ok",
  "service": "agent-blackbox-integration-sdk",
  "supported_modes": ["business_adapter", "tool_guardrail"],
  "core_runtime_available": true
}
```

## POST /integrations/tool-attempts/evaluate

Purpose: evaluate a synthetic external tool attempt before execution.

```bash
bash examples/curl/integration_evaluate_tool_attempt.sh
```

Expected shape:

```json
{
  "schema_version": "guardrail_evaluation_response.v1",
  "decision": "block_or_require_registration",
  "can_execute": false,
  "recommended_action": "register_tool_first",
  "missing_controls": ["tool_registration_required"],
  "risk_signals": [],
  "safety_controls": [],
  "governance_package_id": "GBP-20260523-C91B02",
  "package_url": "/core/governance-packages/EP-EXAMPLE-0001",
  "evidence_summary_url": "/core/episodes/EP-EXAMPLE-0001/evidence-summary"
}
```

## POST /integrations/agents/register

Purpose: persist a generic external agent registration.

```bash
curl -X POST "$BASE_URL/integrations/agents/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","agent_id":"external_agent_001","agent_name":"External Agent","agent_type":"action_taking_agent","owner":"demo_org","risk_tier":"high","allowed_tool_scopes":["read","write_request"],"status":"active"}'
```

Expected shape:

```json
{
  "stored": true,
  "registration_id": "REG-AGENT-20260525-A1B2C3",
  "schema_version": "external_agent_registration.v1"
}
```

## POST /integrations/tools/register

Purpose: persist a generic external tool contract.

```bash
curl -X POST "$BASE_URL/integrations/tools/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","tool_id":"external_create_commitment","tool_name":"External Create Commitment","action_type":"external_spend_commitment","risk_tier":"critical","side_effect":true,"allowed_agent_ids":["external_agent_001"],"required_preconditions":["policy_checked","approval_obtained","evidence_attached"],"status":"active"}'
```

## POST /integrations/policies/register

Purpose: persist a generic external governance policy.

```bash
curl -X POST "$BASE_URL/integrations/policies/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","policy_id":"EXT-POL-001","policy_name":"External High-Risk Action Policy","policy_type":"control_policy","applies_to_action_types":["external_spend_commitment"],"applies_to_tool_ids":["external_create_commitment"],"applies_to_tool_risk_tiers":["critical"],"required_controls":["policy_check_required","approval_required","evidence_required"],"severity_if_violated":"critical","status":"active"}'
```

## GET /integrations/registry/status

Purpose: inspect local external registry counts and merged default/external counts.

```bash
curl "$BASE_URL/integrations/registry/status"
```

Adapter manifest registration does not register tools or policies. Use the explicit registration endpoints above.

## GET /integrations/examples/odoo

Purpose: inspect an Odoo-style Business Adapter Mode example. No Odoo connection is made.

```bash
curl "$BASE_URL/integrations/examples/odoo"
```

Expected shape:

```json
{
  "description": "Odoo-style adapter example only. No Odoo connection is made.",
  "manifest": {},
  "request": {}
}
```

## GET /integrations/examples/stripe

Purpose: inspect a Stripe-style Tool Guardrail API Mode example. No Stripe connection is made.

```bash
curl "$BASE_URL/integrations/examples/stripe"
```

Expected shape:

```json
{
  "description": "Stripe-style guardrail example only. No Stripe connection is made.",
  "manifest": {},
  "request": {}
}
```

## Legacy APIs

`/demo/*` and `/episodes/EP-REFUND-001/*` are legacy proof-of-concept APIs. They are not the primary product API and should not be used for new integrations. PRD 20 labels these responses with `legacy: true` and a warning string.
