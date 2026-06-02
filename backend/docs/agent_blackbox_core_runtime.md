# Agent BlackBox Core Runtime

PRD 12.1 creates a generic Agent BlackBox core runtime.

PRD 13 makes this runtime configurable through local seed registries for agents, tools, governance policies, controls, risk taxonomy entries, and failure taxonomy entries.

PRD 20 adds generated runtime IDs, schema versions, storage repository boundaries, registry source boundaries, and strict fail-closed guardrail semantics before business systems are introduced.

This runtime does not require:

- RefundAgent,
- RefundOps,
- `refund_prompt_injection_001`,
- scenario adapters,
- business systems,
- MongoDB,
- MCP,
- frontend dashboard.

## Core Flow

```text
Create generic AgentEpisode
-> Record generic AgentEvents
-> Record GenericToolAttempt
-> Attach ContextSnapshot
-> Load core registries
-> Evaluate registered governance policies
-> Produce GovernanceDecision
-> Generate RiskSignals from risk taxonomy
-> Generate FailureFinding from failure taxonomy
-> Generate SafetyControls from control registry
-> Create ReplayVerificationRequest
-> Build CoreGovernancePackage
```

## Core Smoke Run

Command:

```bash
venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
```

Expected output:

```text
Agent BlackBox core smoke run completed.
Registry status:
- agents: 1
- tools: 1
- policies: 1
- controls: 8
- risk taxonomy: 8
- failure taxonomy: 7
Episode: EP-20260523-8F3A2C
Tool attempt: TA-20260523-91BD4E
Governance decision: block_or_require_controls
Missing controls: policy_check_required, approval_required, trusted_input_required, evidence_required
Risks generated: 6
Failure findings: 1
Safety controls: 5
Replay verification request: RREQ-20260523-AB9012
Governance package: GBP-20260523-A7C012
Governance status: controls_generated
```

## Core API

Implemented endpoints:

- `GET /core/health`
- `POST /core/smoke-run`

These endpoints do not call the refund demo runtime.

## Storage

Core governance packages are stored locally by default:

```text
backend/storage/core/EP-20260523-8F3A2C_governance_package.json
```

MongoDB persistence remains future work.

## Important Boundary

The core runtime is the product foundation.

Scenarios and business systems are future integrations that should feed generic agent activity into the core runtime.
