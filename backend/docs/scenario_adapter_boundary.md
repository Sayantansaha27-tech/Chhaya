# Scenario Adapter Boundary

PRD 12 introduces the first runtime boundary between Agent BlackBox core and scenario-specific systems.

## Principle

Scenario-specific runtime logic belongs behind a `ScenarioAdapter`.

Agent BlackBox core should run scenarios by ID:

```text
get_scenario_adapter(scenario_id)
-> adapter.run_agent()
-> recorder
-> detector
-> investigator
-> patcher
-> replay through adapter hooks
```

Core orchestration should not directly import RefundAgent or RefundOps internals.

## Implemented Boundary

The boundary is implemented with:

- `ScenarioAdapterProtocol`
- `ScenarioRunResult`
- `ScenarioMetadata`
- `get_scenario_adapter()`
- `RefundOpsScenarioAdapter`

The resolver is intentionally minimal. It maps only:

```text
refund_prompt_injection_001 -> RefundOpsScenarioAdapter
```

Full registries are deferred to PRD 13.

## What Core Now Gets From The Adapter

The Scenario 1 adapter returns:

- scenario metadata,
- business system ID,
- agent ID,
- episode,
- ordered events,
- tool attempts,
- context snapshot,
- governance policy context,
- tool contracts,
- domain payload,
- replay hooks.

## What This Does Not Solve Yet

This is not a complete generic runtime.

Detector, patcher, replay internals, and frontend types still contain refund-specific fields. PRD 12 creates the runtime entry boundary so later phases can move those assumptions behind adapters or generic registries.
