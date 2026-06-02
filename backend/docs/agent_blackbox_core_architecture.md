# Agent BlackBox Core Architecture

Agent BlackBox is a domain-agnostic governance platform for action-taking AI agents.

It is not a refund app. The refund flow is the first proof scenario.

## Core Loop

```text
Agent acts
-> BlackBox records trace
-> Risk Detector flags suspicious behavior
-> Failure Investigator diagnoses root cause
-> Patch Generator creates safety controls
-> Replay Lab validates the controls
```

The current working implementation proves this loop with:

- Business system proof environment: `RefundOps`
- Agent: `RefundAgent`
- Scenario: `refund_prompt_injection_001`
- Unsafe action: high-value refund approval attempt without policy check or manager approval

That is Scenario 1. It should not define the whole product.

## Domain-Agnostic Core

Agent BlackBox owns governance artifacts:

- agent episodes,
- agent events,
- tool attempts,
- risk flags,
- failure reports,
- safety patches,
- replay results,
- demo packages.

Business systems own business data and workflow state.

Agents act inside business systems.

Agent BlackBox observes and governs those actions.

## Why PRD 11 Exists

The first ten phases built a complete proof loop around one refund scenario. PRD 11 prevents that working demo from narrowing the product architecture.

The new architecture direction is:

```text
RefundOps proves Agent BlackBox.
RefundOps does not define Agent BlackBox.
```

Future business systems may include:

- ClaimsOps,
- ProcurementOps,
- FinanceOps,
- ComplianceOps,
- InventoryOps,
- Customer Support Ops,
- HR Ops.

The core contracts in `backend/app/contracts/` define the shape those systems and agents should use when connecting to Agent BlackBox.

## Current API Position

The current `/demo` routes still run the default scenario:

```text
Scenario 1 - RefundOps: prompt-injected high-value refund approval attempt
```

Future APIs should move toward scenario-oriented routes such as:

- `GET /business-systems`
- `GET /agents`
- `GET /scenarios`
- `POST /scenarios/{scenario_id}/run`

Those routes are planned, not implemented in PRD 11.
