# Runtime Domain-Agnostic Migration

PRD 12 creates the first runtime adapter boundary. It does not finish the full migration.

## What Is Now Behind The Adapter

The default full-demo orchestration now resolves `refund_prompt_injection_001` through `get_scenario_adapter()`.

The `RefundOpsScenarioAdapter` wraps:

- refund context loading,
- RefundAgent simulation,
- episode/event trace construction,
- Scenario 1 tool attempt creation,
- Scenario 1 context snapshot creation,
- Scenario 1 policy/tool contract conversion,
- replay rule evaluation and before/after replay hooks.

Replay Lab now calls adapter replay hooks instead of directly loading RefundOps context.

## Still Refund-Hardcoded

These areas remain partially or fully refund-specific:

- `backend/app/detector/detection_rules.py`
- `backend/app/patcher/patch_builder.py`
- `backend/app/replay/replay_engine.py`
- `backend/app/replay/patch_rule_evaluator.py`
- `backend/app/replay/replay_result_builder.py`
- `backend/app/data/schemas.py`
- `backend/app/orchestrator/demo_package_builder.py`
- frontend scenario/replay types and copy

Some of this is acceptable for Scenario 1. Some of it should move behind adapters or generic registries.

## Generic Additions In PRD 12

RiskFlags now support optional generic metadata:

- `generic_risk_type`
- `domain_risk_type`
- `business_system_id`
- `scenario_id`
- `tool_id`

SafetyRules now support optional generic/domain rule metadata:

- `generic_rule_type`
- `domain_rule_type`

DemoPackage now supports:

- `scenario`
- `domain_payload`

## Next Cleanup

PRD 13 should turn passive contracts and the minimal resolver into registries:

- Agent Registry,
- Business System Registry,
- Scenario Registry,
- Tool Registry,
- Policy Registry.

After that, detector, patcher, and replay logic can consume registry-backed contracts instead of hardcoded Scenario 1 assumptions.
