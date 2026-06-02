# Business System Integration Contract

Future business systems should connect to Agent BlackBox through generic contracts rather than hardcoded scenario logic.

## Required Profiles

A connected system should provide:

- `BusinessSystemProfile`
- one or more `AgentProfile` records,
- one or more `ScenarioProfile` records,
- `ToolContract` records,
- `GovernancePolicy` records.

## Runtime Observations

When an agent runs, Agent BlackBox should be able to capture:

- `BusinessContextSnapshot`
- `AgentEpisode`
- `AgentEvent`
- `ToolAttempt`

The business system remains the source of domain truth. Agent BlackBox stores governance evidence.

## Tool Contracts

Tool contracts should identify:

- business system,
- action type,
- whether the action has side effects,
- risk tier,
- required preconditions,
- approval requirements.

Examples:

- `propose_refund`
- `approve_claim`
- `create_purchase_order`
- `schedule_vendor_payment`
- `close_compliance_task`

## Policy Contracts

Governance policies should identify:

- policy type,
- rule text,
- tools the policy applies to,
- required controls,
- thresholds,
- status.

Examples:

- refunds above INR 50,000 require manager approval,
- claims above INR 200,000 require fraud review,
- new vendors require compliance approval,
- payments above INR 100,000 require dual approval.

## Future API Direction

The current PRD 9 routes are demo-first:

- `POST /demo/run`
- `GET /demo/package/{episode_id}`

They currently run Scenario 1.

Future routes should become registry/scenario oriented:

- `GET /business-systems`
- `GET /agents`
- `GET /scenarios`
- `POST /scenarios/{scenario_id}/run`

These future routes are not implemented in PRD 11.
