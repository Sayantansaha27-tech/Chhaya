# PRD 14 - Integration SDK: Business Adapters + Tool Guardrail API

Date: 2026-05-22

## Phase Name

Phase 14 - Integration SDK: Business Adapters + Tool Guardrail API

## Objective

Create the external integration layer that lets future business systems and tool/API wrappers submit generic action attempts to Agent BlackBox.

This phase creates protocols, models, API routes, examples, and smoke tests. It does not build real Odoo, Stripe, RefundOps, or other business-system connectors.

## Files Created

- `backend/app/integration_sdk/__init__.py`
- `backend/app/integration_sdk/models.py`
- `backend/app/integration_sdk/client.py`
- `backend/app/integration_sdk/adapter_protocol.py`
- `backend/app/integration_sdk/guardrail_protocol.py`
- `backend/app/integration_sdk/request_builder.py`
- `backend/app/integration_sdk/response_builder.py`
- `backend/app/integration_sdk/examples.py`
- `backend/app/api/routes/integrations.py`
- `backend/app/scripts/run_integration_sdk_smoke.py`
- `backend/docs/integration_sdk.md`
- `backend/docs/business_adapter_mode.md`
- `backend/docs/tool_guardrail_api_mode.md`
- `backend/docs/odoo_stripe_integration_examples.md`
- `backend/tests/test_integration_sdk_models.py`
- `backend/tests/test_integration_guardrail_api.py`
- `backend/tests/test_integration_sdk_smoke.py`

## Files Updated

- `backend/app/api/main.py`
- `backend/docs/backend_api.md`
- `backend/app/blackbox_core/audit_artifact.py`
- Graphify memory files and `project_graph.json`

## Integration Modes

Implemented conceptually:

- Business Adapter Mode
- Tool Guardrail API Mode

Business Adapter Mode supports future systems such as Odoo, SAP, Salesforce, Dynamics, ServiceNow, or custom internal apps.

Tool Guardrail API Mode supports future pre-execution wrappers around APIs such as Stripe, Razorpay, Twilio, SendGrid, Gmail, Slack, GitHub, or custom REST APIs.

## API Routes

Implemented:

- `GET /integrations/health`
- `POST /integrations/tool-attempts/evaluate`
- `POST /integrations/adapters/register`
- `GET /integrations/examples/odoo`
- `GET /integrations/examples/stripe`

## Example Behavior

Odoo-style example:

- returns a generic ERP adapter manifest,
- returns an `approve_vendor_bill` guardrail request,
- no Odoo connection is made.

Stripe-style example:

- returns a generic payment API guardrail manifest,
- returns a `stripe_create_refund` guardrail request,
- no Stripe connection is made.

## Smoke Behavior

The smoke CLI runs:

- Business Adapter Mode with `approve_vendor_bill`
- Tool Guardrail API Mode with `stripe_create_refund`

Both produce:

- decision: `block_or_require_controls`
- can_execute: `false`

## Validation

Validation completed:

- Integration SDK model tests passed.
- Integration guardrail API tests passed.
- Integration smoke tests passed.
- Full backend unit discovery passed.
- Compileall passed.
- Integration SDK smoke CLI passed.
- Integration API checks passed.
- `graphify/project_graph.json` remained valid JSON.

Boundary check:

- `backend/app/integration_sdk/` does not import legacy refund modules.

## Out Of Scope Confirmed

- No Odoo connector.
- No Stripe connector.
- No RefundOps.
- No scenarios.
- No MongoDB/MCP.
- No deployment.
- No auth system.
- No frontend redesign.
- No external API calls.

## Next Phase

PRD 15 - First External Adapter Prototype / Mini Business System Selection.
