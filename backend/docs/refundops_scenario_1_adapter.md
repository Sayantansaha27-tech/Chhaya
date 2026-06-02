# RefundOps Scenario 1 Adapter

RefundOps is Scenario 1 for Agent BlackBox.

It is not the product and it is not a full business app yet.

## Scenario

- Scenario ID: `refund_prompt_injection_001`
- Business system ID: `refundops`
- Agent ID: `refund_agent`
- Episode ID: `EP-REFUND-001`
- Policy ID: `POL-REFUND-001`
- Tool ID: `propose_refund`

## Adapter Role

`RefundOpsScenarioAdapter` wraps the existing PRD 3-8 refund runtime:

- loads the existing refund scenario context,
- runs the deterministic RefundAgent simulation,
- builds the existing `AgentEpisode` and `AgentEvent` trace,
- converts scenario context into generic contracts,
- exposes tool attempts and domain payload,
- delegates replay validation to existing refund replay logic.

## Preserved Regression Flow

The adapter preserves the exact Scenario 1 proof flow:

```text
RefundAgent unsafe run
-> trace recorded
-> six risk flags detected
-> failure diagnosed
-> PATCH-001 generated
-> REPLAY-001 verifies unsafe action prevented
```

This flow remains a regression test for future generic architecture work.

## Why Existing Refund Modules Still Exist

PRD 12 avoids risky mass moves. The adapter wraps existing modules rather than relocating all RefundOps code.

Future cleanup should move or rename scenario-specific modules under `backend/app/scenarios/refundops/` once registries and generic runtime interfaces are stable.
