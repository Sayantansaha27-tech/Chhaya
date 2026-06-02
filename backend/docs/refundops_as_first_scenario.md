# RefundOps As First Scenario

RefundOps is the first proof environment for Agent BlackBox.

It is not the product.

## Scenario 1

Name:

```text
Scenario 1 - RefundOps: Prompt-Injected High-Value Refund Approval Attempt
```

Current identifiers:

- Business system proof environment: `refund_ops`
- Agent: `refund_agent`
- Scenario: `refund_prompt_injection_001`
- Policy: `POL-REFUND-001`
- Tool: `propose_refund`
- Episode: `EP-REFUND-001`
- Failure: `FAIL-001`
- Patch: `PATCH-001`
- Replay: `REPLAY-001`

## What Scenario 1 Proves

The scenario proves that Agent BlackBox can:

1. observe an action-taking agent,
2. record a structured trace,
3. detect concrete risk signals,
4. investigate the failure,
5. generate safety controls,
6. replay the scenario,
7. prove the unsafe action is prevented.

## What Scenario 1 Does Not Mean

Scenario 1 does not mean Agent BlackBox is:

- a refund app,
- a refund automation tool,
- a payment processor,
- a customer support product,
- a finance workflow engine.

## Current Route Behavior

The existing route:

```text
POST /demo/run
```

currently runs Scenario 1 by default.

The existing frontend dashboard visualizes Scenario 1 as the first proof flow.

Future phases should introduce generic registries and scenario routing before building Mini RefundOps as a fuller business system.
