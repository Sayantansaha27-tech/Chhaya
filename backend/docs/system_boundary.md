# System Boundary

Agent BlackBox must keep three layers separate:

1. Business System
2. Agent
3. Agent BlackBox

## Business System

The business system owns domain data and workflow state.

Examples:

- RefundOps,
- ClaimsOps,
- ProcurementOps,
- FinanceOps,
- ComplianceOps,
- InventoryOps.

The business system exposes tools, APIs, policies, records, and workflow state. It does not diagnose AI-agent failures.

## Agent

The agent acts inside a business system.

Examples:

- RefundAgent,
- ClaimsAgent,
- ProcurementAgent,
- FinanceAgent,
- ComplianceAgent.

The agent reads context, selects tools, and attempts actions. It may fail by misusing context, skipping policy, following untrusted input, or attempting unsafe tool calls.

## Agent BlackBox

Agent BlackBox governs the agent.

It owns:

- trace recording,
- risk detection,
- failure investigation,
- safety patch generation,
- replay validation,
- audit packaging in a later phase.

Agent BlackBox should not become the business workflow engine. It observes and governs actions; it does not replace RefundOps, ClaimsOps, ProcurementOps, FinanceOps, or ComplianceOps.

## Correct Boundary

```text
Business systems operate.
Agents act.
Agent BlackBox governs.
```

## Current Scenario Boundary

The current refund scenario is a proof environment:

- `RefundOps` is Scenario 1.
- `RefundAgent` is the first governed action-taking agent.
- `Agent BlackBox` records, detects, investigates, patches, and replays the failure.

Mini RefundOps is not built in PRD 11. It should come later after core registries and governance contracts are stable.
