# Integration SDK

PRD 14 adds the Integration SDK for Agent BlackBox.

The SDK is the external connection layer between Agent BlackBox Core and future business systems, agent runtimes, or tool/API wrappers.

It does not implement Odoo, Stripe, RefundOps, scenarios, MongoDB, MCP, deployment, or auth.

## What It Provides

The Integration SDK provides:

- integration models,
- business adapter protocol,
- tool guardrail protocol,
- request builder,
- response builder,
- lightweight local Python client,
- FastAPI integration routes,
- static Odoo-style and Stripe-style examples,
- smoke CLI for both integration modes.

`BlackBoxClient` includes local validation helpers for adapter, agent, tool, and policy registration. These helpers return accepted responses but do not persist production registries in PRD 14.

## Integration Modes

Agent BlackBox supports two modes:

1. Business Adapter Mode
2. Tool Guardrail API Mode

Business Adapter Mode is for systems like ERP, CRM, workflow, or service-management platforms.

Tool Guardrail API Mode is for direct tool/API wrappers where an application checks Agent BlackBox before making an external API call.

## Core Flow

```text
External system or tool wrapper
-> GuardrailEvaluationRequest
-> Agent BlackBox core registries and policy engine
-> GovernanceDecision
-> RiskSignals
-> SafetyControls
-> GuardrailEvaluationResponse
```

Agent BlackBox returns a decision. It does not execute the external action.

## Python Client

Local example:

```python
from backend.app.integration_sdk import BlackBoxClient
from backend.app.integration_sdk.examples import build_stripe_like_request

client = BlackBoxClient()
response = client.evaluate_tool_attempt(build_stripe_like_request())

assert response.can_execute is False
```

## API Routes

Implemented routes:

- `GET /integrations/health`
- `POST /integrations/tool-attempts/evaluate`
- `POST /integrations/adapters/register`
- `GET /integrations/examples/odoo`
- `GET /integrations/examples/stripe`

## Current Limits

PRD 14 intentionally keeps persistence light.

Adapter registration validates and echoes the manifest, but does not create a production adapter registry.

No external network calls are made.
