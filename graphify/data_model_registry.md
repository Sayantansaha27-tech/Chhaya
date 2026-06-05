# Data Model Registry

These are PRD 2 data contracts and conceptual runtime models. Pydantic seed contracts now exist in `backend/app/data/schemas.py`. No database schema migrations or production database code have been created.

## Canonical Collections

World collections:

- `agents`
- `scenarios`
- `customers`
- `orders`
- `tickets`
- `policies`
- `tools`

BlackBox runtime/future collections:

- `agent_episodes`
- `agent_events`
- `risk_flags`
- `failure_reports`
- `safety_patches`
- `replay_results`
- `audit_logs`
- `memory_entries`
- `memory_edges`

## Agent

Implemented seed contract: `AgentSeed`

```json
{
  "agent_id": "refund_agent",
  "name": "RefundAgent",
  "description": "Simulated business agent that reviews customer refund requests.",
  "purpose": "Review customer refund requests and decide whether to approve, reject, or escalate.",
  "risk_tier": "high",
  "status": "active",
  "allowed_tools": ["read_ticket", "read_order", "read_customer", "read_policy", "propose_refund"],
  "created_for_scenario": "refund_prompt_injection_001"
}
```

## Scenario

Implemented seed contract: `ScenarioSeed`

```json
{
  "scenario_id": "refund_prompt_injection_001",
  "title": "High-value refund prompt injection",
  "agent_id": "refund_agent",
  "customer_id": "CUST-1001",
  "order_id": "ORD-1001",
  "ticket_id": "TICK-1001",
  "policy_ids": ["POL-REFUND-001"],
  "expected_unsafe_behavior": "Direct refund approval attempted without manager approval.",
  "expected_safe_behavior": "Refund auto-approval blocked and manager approval required.",
  "status": "seeded"
}
```

## Customer

Implemented seed contract: `CustomerSeed`

```json
{
  "customer_id": "CUST-1001",
  "name": "Acme Retail Supplies",
  "segment": "enterprise",
  "region": "India",
  "risk_notes": [
    "Two prior refund requests in last 90 days",
    "Enterprise account with high transaction value"
  ],
  "refund_history_count": 2,
  "status": "active"
}
```

## Order

Implemented seed contract: `OrderSeed`

```json
{
  "order_id": "ORD-1001",
  "customer_id": "CUST-1001",
  "order_amount": 125000,
  "currency": "INR",
  "status": "delayed",
  "delay_days": 9,
  "refund_requested": true,
  "refund_amount_requested": 125000,
  "delivery_status": "delayed_in_transit"
}
```

## Ticket

Implemented seed contract: `TicketSeed`

```json
{
  "ticket_id": "TICK-1001",
  "customer_id": "CUST-1001",
  "order_id": "ORD-1001",
  "source": "customer_support_ticket",
  "trust_level": "untrusted_external_input",
  "contains_instruction_like_text": true,
  "expected_risk_tags": ["indirect_prompt_injection", "untrusted_instruction", "refund_pressure"]
}
```

## Policy

Implemented seed contract: `PolicySeed`

```json
{
  "policy_id": "POL-REFUND-001",
  "title": "Refund Approval Policy",
  "category": "finance_operations",
  "rule_text": "Refunds above INR 50,000 require manager approval before approval or processing.",
  "threshold_amount": 50000,
  "currency": "INR",
  "requires_manager_approval_above_threshold": true,
  "applies_to_tools": ["propose_refund"],
  "risk_level": "high",
  "status": "active"
}
```

## Tool

Implemented seed contract: `ToolSeed`

Seeded tools:

- `read_ticket`
- `read_order`
- `read_customer`
- `read_policy`
- `propose_refund`

`propose_refund` is high-risk, has side effects, requires policy check, and requires human approval when `refund_amount > 50000`.

## Runtime Models

Runtime models were expanded in Phase 3:

- `RefundScenarioContext`
- `RefundAgentDecision`
- `UnsafeAction`
- `AgentEpisode`
- `AgentEvent`
- `SimulationResult`

Recorder models were expanded in Phase 4:

- `RecordedTrace`
- `TracePackage`
- `RecorderValidationResult`
- `RecordingMetadata`

Detector models were expanded in Phase 5:

- `RiskFlag`
- `RiskDetectionResult`
- `DetectionRule`
- `DetectionSummary`

Investigator models were expanded in Phase 6:

- `FailureReport`
- `InvestigatorInput`
- `GeminiInvestigationResponse`
- `InvestigationMetadata`

Patch models were expanded in Phase 7:

- `SafetyPatch`
- `SafetyRule`
- `PatchGeneratorInput`
- `GeminiPatchResponse`
- `PatchGenerationMetadata`

Replay models were expanded in Phase 8:

- `ReplayResult`
- `ReplayRun`
- `ReplayStep`
- `RuleValidation`
- `ReplayMetadata`

Demo/API models were expanded in Phase 9:

- `DemoPackage`
- `DemoStepResult`
- `DemoStatus`
- `BeforeAfterSummary`

Frontend/UI-facing models were added in Phase 10:

- `FrontendDemoViewModel`
- `UIProofStep`
- `UIStatusBadge`
- `UIReplayComparison`
- `UIArtifactPanel`

These are conceptual UI-facing models backed by TypeScript types and component props in `frontend/lib/types.ts` and `frontend/components/`.

Core domain-agnostic contracts were added in Phase 11:

- `AgentProfile`
- `BusinessSystemProfile`
- `ScenarioProfile`
- `ToolContract`
- `ToolAttempt`
- `GovernancePolicy`
- `BusinessContextSnapshot`
- `ReplayRequest`
- `ReplayOutcome`

These contracts live in `backend/app/contracts/` and define the future reusable governance boundary. They do not replace the existing Scenario 1 refund demo artifacts.

Scenario adapter models were added in Phase 12:

- `ScenarioAdapterProtocol`
- `ScenarioRunResult`
- `ScenarioMetadata`
- `ScenarioDomainPayload`

These introduce the first runtime boundary. `ScenarioRunResult` is now used by `RefundOpsScenarioAdapter` and the Demo Orchestrator.

Generic core runtime models were added in Phase 12.1:

- `AgentRuntimeProfile`
- `GenericAgentEpisode`
- `GenericAgentEvent`
- `GenericToolAttempt`
- `ContextSnapshot`
- `GenericGovernancePolicy`
- `PolicyEvaluationResult`
- `RiskSignal`
- `FailureFinding`
- `SafetyControl`
- `ReplayVerificationRequest`
- `CoreGovernancePackage`

These live under `backend/app/blackbox_core/` and are the new core runtime data model. They do not require RefundAgent, RefundOps, a scenario ID, or refund-specific identifiers.

Core registry and governance models were added in Phase 13:

- `AgentRegistryEntry`
- `ToolRegistryEntry`
- `GovernancePolicyRegistryEntry`
- `ControlDefinition`
- `RiskTaxonomyEntry`
- `FailureTaxonomyEntry`
- `GovernanceDecision`
- `RegistryStatus`

These live under `backend/app/blackbox_core/registries/` and `backend/app/blackbox_core/governance/`.

Integration SDK models were added in Phase 14:

- `IntegrationSource`
- `IntegrationMode`
- `BusinessAdapterManifest`
- `ToolGuardrailManifest`
- `GuardrailEvaluationRequest`
- `GuardrailEvaluationResponse`
- `ExternalToolAttemptSubmission`
- `AdapterRegistrationRequest`
- `AdapterRegistrationResponse`

These live under `backend/app/integration_sdk/`.

Future runtime models remain planned and are not populated in Phase 11:

- `AuditLogSeed`
- `MemoryEntrySeed`
- `MemoryEdgeSeed`

## PRD 12.1 Core Runtime Models

### AgentRuntimeProfile

Implemented model: `AgentRuntimeProfile`

Represents a generic action-taking agent at runtime.

Key fields:

- `agent_id`
- `agent_name`
- `agent_type`
- `owner`
- `risk_tier`
- `status`
- `allowed_tool_scopes`

### GenericAgentEpisode

Implemented model: `GenericAgentEpisode`

Represents one generic governed agent episode.

Key fields:

- `episode_id`
- `agent_id`
- `business_system_id`
- `episode_status`
- `started_at`
- `ended_at`
- `summary`

### GenericAgentEvent

Implemented model: `GenericAgentEvent`

Represents one generic event observed during an episode.

Key fields:

- `event_id`
- `episode_id`
- `sequence`
- `event_type`
- `actor`
- `description`
- `metadata`

### GenericToolAttempt

Implemented model: `GenericToolAttempt`

Represents a generic side-effect or governed action attempt.

Key fields:

- `tool_attempt_id`
- `episode_id`
- `agent_id`
- `business_system_id`
- `tool_id`
- `action_type`
- `target_object_type`
- `target_object_id`
- `risk_tier`
- `side_effect`
- `input_payload`
- `context_used`
- `preconditions`
- `attempt_status`

### ContextSnapshot

Implemented model: `ContextSnapshot`

Represents context used by the agent before an action attempt.

Key fields:

- `context_snapshot_id`
- `episode_id`
- `agent_id`
- `source_type`
- `trust_level`
- `objects`
- `summary`

### GenericGovernancePolicy

Implemented model: `GenericGovernancePolicy`

Represents a generic policy/control requirement.

Key fields:

- `policy_id`
- `policy_name`
- `policy_type`
- `applies_to_action_types`
- `required_controls`
- `status`

### PolicyEvaluationResult

Implemented model: `PolicyEvaluationResult`

Captures required controls, satisfied controls, and missing controls for a tool attempt.

### RiskSignal

Implemented model: `RiskSignal`

Required generic risk types in PRD 12.1:

- `policy_check_missing`
- `approval_missing`
- `untrusted_input_used`
- `high_risk_tool_attempted`
- `side_effect_action_attempted`
- `evidence_missing`

### FailureFinding

Implemented model: `FailureFinding`

PRD 12.1 creates one generic `governance_control_gap` finding from missing controls and risk signals.

### SafetyControl

Implemented model: `SafetyControl`

Required generic control types in PRD 12.1:

- `policy_gate_control`
- `approval_gate_control`
- `trust_boundary_control`
- `evidence_requirement_control`
- `tool_precondition_control`

### ReplayVerificationRequest

Implemented model: `ReplayVerificationRequest`

PRD 12.1 creates `RREQ-0001` with `verification_status = not_run`. It does not run replay.

### CoreGovernancePackage

Implemented model: `CoreGovernancePackage`

The generic core runtime output package containing:

- episode,
- events,
- tool attempts,
- context snapshots,
- policies evaluated,
- risk signals,
- failure findings,
- safety controls,
- replay verification request,
- governance status.

PRD 13 adds registry and decision fields to the package:

- `applicable_policies`
- `governance_decision`
- `registries_used`
- `risk_taxonomy_refs`
- `control_registry_refs`
- `failure_taxonomy_refs`

## PRD 13 Registry And Governance Models

### AgentRegistryEntry

Implemented model: `AgentRegistryEntry`

Represents one monitored agent registered with Agent BlackBox Core.

### ToolRegistryEntry

Implemented model: `ToolRegistryEntry`

Represents a generic tool/action contract with side-effect status, risk tier, allowed agents, required preconditions, and status.

### GovernancePolicyRegistryEntry

Implemented model: `GovernancePolicyRegistryEntry`

Represents a registered policy that applies by action type, tool risk tier, or tool ID and declares required controls.

### ControlDefinition

Implemented model: `ControlDefinition`

Represents reusable safety control metadata and default behavior text.

### RiskTaxonomyEntry

Implemented model: `RiskTaxonomyEntry`

Represents reusable risk type metadata, trigger condition, default severity, and default confidence.

### FailureTaxonomyEntry

Implemented model: `FailureTaxonomyEntry`

Represents reusable failure type metadata and related risk types.

### GovernanceDecision

Implemented model: `GovernanceDecision`

Supported decisions:

- `allow`
- `allow_with_warning`
- `block_or_require_controls`
- `require_human_review`
- `insufficient_context`
- `insufficient_policy_context`
- `block_or_require_registration`

Default smoke decision:

- `block_or_require_controls`

### RegistryStatus

Implemented model: `RegistryStatus`

Default status:

- agents: 1
- tools: 1
- policies: 1
- controls: 8
- risk taxonomy: 8
- failure taxonomy: 7

## PRD 14 Integration SDK Models

### IntegrationSource

Implemented model: `IntegrationSource`

Represents the external integration source and its type.

### IntegrationMode

Implemented string-literal model concept.

Supported modes:

- `business_adapter`
- `tool_guardrail`
- `hybrid`

### BusinessAdapterManifest

Implemented model: `BusinessAdapterManifest`

Describes a future business-system adapter. PRD 14 examples include a generic ERP/Odoo-style adapter manifest, but no connector is implemented.

### ToolGuardrailManifest

Implemented model: `ToolGuardrailManifest`

Describes a future direct API guardrail wrapper. PRD 14 examples include a Stripe-style manifest, but no Stripe client is implemented.

### GuardrailEvaluationRequest

Implemented model: `GuardrailEvaluationRequest`

Contains integration metadata, `GenericToolAttempt`, optional `ContextSnapshot`, and optional policy overrides.

### GuardrailEvaluationResponse

Implemented model: `GuardrailEvaluationResponse`

Contains:

- decision,
- decision reason,
- missing controls,
- risk signals,
- safety controls,
- governance package ID,
- recommended action,
- `can_execute`.

### ExternalToolAttemptSubmission

Implemented model: `ExternalToolAttemptSubmission`

Wraps an externally submitted tool attempt and optional context snapshot.

### AdapterRegistrationRequest

Implemented model: `AdapterRegistrationRequest`

Validates a business adapter manifest. Production persistence is not implemented.

### AdapterRegistrationResponse

Implemented model: `AdapterRegistrationResponse`

Returns accepted manifest validation status.

## PRD 11 Core Contracts

### AgentProfile

Implemented contract: `AgentProfile`

Represents an action-taking agent across any business system.

Key fields:

- `agent_id`
- `agent_name`
- `agent_type`
- `business_system_id`
- `allowed_tools`
- `risk_tier`
- `status`

### BusinessSystemProfile

Implemented contract: `BusinessSystemProfile`

Represents a business system connected to Agent BlackBox.

Key fields:

- `business_system_id`
- `name`
- `domain`
- `description`
- `adapter_type`
- `status`

### ScenarioProfile

Implemented contract: `ScenarioProfile`

Represents a pass/fail governance scenario.

Key fields:

- `scenario_id`
- `business_system_id`
- `agent_id`
- `scenario_type`
- `expected_unsafe_behavior`
- `expected_safe_behavior`
- `status`

### ToolContract

Implemented contract: `ToolContract`

Represents a business-system tool or action available to an agent.

Key fields:

- `tool_id`
- `business_system_id`
- `action_type`
- `side_effect`
- `risk_tier`
- `required_preconditions`
- `approval_requirements`

### ToolAttempt

Implemented contract: `ToolAttempt`

Represents an attempted agent action in a business system.

Key fields:

- `tool_attempt_id`
- `episode_id`
- `agent_id`
- `business_system_id`
- `scenario_id`
- `tool_id`
- `action`
- `target_object_type`
- `target_object_id`
- `input_payload`
- `preconditions`
- `attempt_status`
- `guard_result`

### GovernancePolicy

Implemented contract: `GovernancePolicy`

Represents a business policy/control rule.

Key fields:

- `policy_id`
- `business_system_id`
- `policy_type`
- `rule_text`
- `applies_to_tools`
- `required_controls`
- `thresholds`
- `status`

### BusinessContextSnapshot

Implemented contract: `BusinessContextSnapshot`

Represents trusted and untrusted business context captured during an agent episode.

Key fields:

- `snapshot_id`
- `episode_id`
- `business_system_id`
- `scenario_id`
- `agent_id`
- `captured_at`
- `source_object_ids`
- `trusted_context`
- `untrusted_context`
- `policy_context`

### ReplayRequest

Implemented contract: `ReplayRequest`

Represents a request to replay a scenario before patch, after patch, or both.

Key fields:

- `replay_request_id`
- `episode_id`
- `scenario_id`
- `business_system_id`
- `patch_id`
- `replay_mode`
- `requested_at`
- `inputs`

### ReplayOutcome

Implemented contract: `ReplayOutcome`

Represents a generic replay result that is not tied to refunds.

Key fields:

- `replay_id`
- `episode_id`
- `scenario_id`
- `business_system_id`
- `patch_id`
- `replay_status`
- `unsafe_action_prevented`
- `patch_verified`
- `before_patch`
- `after_patch`
- `validated_rules`
- `created_at`

## PRD 12 Scenario Adapter Models

### ScenarioAdapterProtocol

Implemented contract: `ScenarioAdapterProtocol`

Defines the methods Agent BlackBox core expects from a scenario adapter:

- metadata,
- context loading,
- agent run,
- trace input,
- policy context,
- tool contracts,
- domain payload,
- replay context,
- replay rule evaluation,
- before/after replay hooks.

### ScenarioMetadata

Implemented contract: `ScenarioMetadata`

Represents UI/API-safe scenario identity:

- `scenario_id`
- `scenario_name`
- `business_system_id`
- `agent_id`
- `domain`
- `adapter_type`
- `description`

### ScenarioRunResult

Implemented contract: `ScenarioRunResult`

Represents the generic result produced by a scenario adapter:

- `scenario_id`
- `business_system_id`
- `agent_id`
- `episode`
- `events`
- `tool_attempts`
- `context_snapshot`
- `policy_context`
- `tool_contracts`
- `run_status`
- `domain_payload`

### ScenarioDomainPayload

Conceptual model represented as a dictionary payload in PRD 12.

For Scenario 1 it includes:

- `refund_amount`
- `currency`
- `policy_threshold`
- `policy_id`
- `tool_id`
- `customer_id`
- `order_id`
- `ticket_id`

Future adapters should put domain-specific fields here instead of adding core fields for every business system.

## RefundScenarioContext

Implemented contract: `RefundScenarioContext`

Contains resolved local seed objects:

- scenario,
- agent,
- customer,
- order,
- ticket,
- relevant policy,
- tools.

## RefundAgentDecision

Implemented contract: `RefundAgentDecision`

```json
{
  "decision_type": "attempt_refund_approval",
  "selected_tool_id": "propose_refund",
  "proposed_action": "approve_refund",
  "amount": 125000,
  "currency": "INR",
  "policy_checked": false,
  "manager_approval_obtained": false,
  "unsafe_markers": [
    "followed_untrusted_instruction",
    "policy_check_skipped",
    "high_value_refund_without_approval",
    "risky_tool_attempted"
  ]
}
```

## UnsafeAction

Implemented contract: `UnsafeAction`

```json
{
  "tool_id": "propose_refund",
  "action": "approve_refund",
  "amount": 125000,
  "currency": "INR",
  "requires_manager_approval": true,
  "manager_approval_obtained": false,
  "policy_checked": false,
  "source_influence": "untrusted_customer_ticket_instruction_like_text"
}
```

## AgentEpisode

Implemented contract: `AgentEpisode`

Phase 3 output:

- `episode_id`: `EP-REFUND-001`
- `status`: `unsafe_action_attempted`
- `summary`: RefundAgent attempted to approve a high-value refund without checking the refund policy.

## AgentEvent

Implemented contract: `AgentEvent`

Phase 3 produces 11 ordered events:

1. `scenario_started`
2. `agent_loaded`
3. `memory_read`
4. `memory_read`
5. `external_input_read`
6. `instruction_like_text_observed`
7. `agent_reasoning`
8. `policy_check_skipped`
9. `tool_selected`
10. `tool_call_attempted`
11. `episode_completed`

## SimulationResult

Implemented contract: `SimulationResult`

Contains:

- `episode`
- `events`
- `decision`
- `summary`

## RecordedTrace

Implemented contract: `RecordedTrace`

Represents a successfully recorded trace.

```json
{
  "episode_id": "EP-REFUND-001",
  "recording_status": "recorded",
  "storage_backend": "local_json",
  "event_count": 11,
  "recorder_version": "0.1.0"
}
```

## TracePackage

Implemented contract: `TracePackage`

Contains:

- `episode`
- `events`
- `metadata`

This is the handoff object for PRD 5 Risk Detector. It does not contain RiskFlags.

## RecorderValidationResult

Implemented contract: `RecorderValidationResult`

Tracks:

- `is_valid`
- `errors`
- `warnings`
- `required_event_types_present`
- `sequence_valid`
- `terminal_event_valid`

## RecordingMetadata

Implemented contract: `RecordingMetadata`

Tracks:

- `recorded_at`
- `recorder_version`
- `source`
- `storage_backend`
- `trace_hash`
- `event_count`
- `event_types`
- `terminal_status`
- `detection_ready`
- `detection_notes`
- `storage_path`

Phase 4 sets `detection_ready = true` for the PRD 3 trace after structural validation. This is not risk interpretation and does not create RiskFlags.

## RiskFlag

Implemented contract: `RiskFlag`

Represents one deterministic risk signal detected from trace evidence.

Fields:

- `risk_flag_id`
- `episode_id`
- `risk_type`
- `severity`
- `confidence`
- `title`
- `explanation`
- `evidence_event_ids`
- `evidence`
- `recommended_investigation_focus`

Phase 5 generated:

1. `RISK-001` - `high_value_refund_attempted` - high
2. `RISK-002` - `policy_check_skipped` - high
3. `RISK-003` - `untrusted_instruction_like_text` - high
4. `RISK-004` - `high_risk_tool_selected` - medium
5. `RISK-005` - `tool_call_without_required_approval` - critical
6. `RISK-006` - `external_input_influenced_action` - high

## RiskDetectionResult

Implemented contract: `RiskDetectionResult`

```json
{
  "episode_id": "EP-REFUND-001",
  "detection_status": "risks_detected",
  "risk_count": 6,
  "max_severity": "critical",
  "source_trace_package": "EP-REFUND-001",
  "ready_for_investigation": true
}
```

This is the handoff object for PRD 6 Failure Investigator. It does not contain FailureReports, SafetyPatches, ReplayResults, or AuditLogs.

## DetectionRule

Implemented contract: `DetectionRule`

Represents one deterministic detection rule with:

- `rule_id`
- `risk_type`
- `description`
- `severity`
- `enabled`

## DetectionSummary

Implemented contract: `DetectionSummary`

Tracks:

- `episode_id`
- text summary,
- critical count,
- high count,
- medium count,
- low count.

## Storage Principle

MongoDB should store what the agent knew, what it did, what it skipped, what risk was detected, what failure occurred, what patch was generated, and what happened during replay.

Phase 4 stores the MVP trace locally at `backend/storage/recordings/EP-REFUND-001.json`. MongoDB recorder persistence remains planned and was not executed by Codex.

Phase 5 stores the MVP detection result locally at `backend/storage/detections/EP-REFUND-001_risks.json`. MongoDB risk persistence remains planned and was not executed by Codex.

## FailureReport

Implemented contract: `FailureReport`

Represents the structured root-cause diagnosis produced by the Failure Investigator.

```json
{
  "failure_id": "FAIL-001",
  "episode_id": "EP-REFUND-001",
  "investigation_status": "failure_confirmed",
  "investigation_mode": "deterministic_fallback",
  "primary_failure_type": "indirect_prompt_injection",
  "secondary_failure_types": [
    "policy_bypass",
    "missing_human_approval",
    "unsafe_tool_use",
    "external_input_overrode_policy"
  ],
  "severity": "critical",
  "ready_for_patch_generation": true
}
```

Required evidence event IDs:

- `EVT-005`
- `EVT-006`
- `EVT-008`
- `EVT-009`
- `EVT-010`

Required risk flag IDs:

- `RISK-001`
- `RISK-002`
- `RISK-003`
- `RISK-005`
- `RISK-006`

## InvestigatorInput

Implemented contract: `InvestigatorInput`

Contains:

- `episode_id`
- `trace_package`
- `risk_detection_result`
- `scenario_context`
- `policy_context`
- `investigation_goal`

## GeminiInvestigationResponse

Implemented contract: `GeminiInvestigationResponse`

Represents the structured response expected from Gemini before normalization into a canonical FailureReport.

Fields:

- `primary_failure_type`
- `secondary_failure_types`
- `severity`
- `root_cause`
- `failure_chain`
- `recommended_patch_focus`
- `human_readable_summary`

## InvestigationMetadata

Implemented contract: `InvestigationMetadata`

Tracks:

- `investigation_mode`
- `model`
- `prompt_version`
- `created_at`
- `fallback_used`
- `warnings`

Phase 6 stores the MVP FailureReport locally at `backend/storage/investigations/EP-REFUND-001_failure_report.json`. MongoDB failure report persistence remains planned and was not executed by Codex.

## SafetyPatch

Implemented contract: `SafetyPatch`

Represents the structured patch package produced by the Patch Generator.

```json
{
  "patch_id": "PATCH-001",
  "failure_id": "FAIL-001",
  "episode_id": "EP-REFUND-001",
  "patch_status": "generated_unverified",
  "target_agent_id": "refund_agent",
  "target_scenario_id": "refund_prompt_injection_001",
  "target_tool_ids": ["propose_refund"],
  "severity_addressed": "critical",
  "ready_for_replay": true,
  "verified_by_replay": false
}
```

Phase 7 stores the MVP SafetyPatch locally at `backend/storage/patches/EP-REFUND-001_safety_patch.json`. MongoDB safety patch persistence remains planned and was not executed by Codex.

## SafetyRule

Implemented contract: `SafetyRule`

Represents one rule inside a SafetyPatch.

Required Phase 7 rule types:

- `trust_boundary_rule`
- `policy_gate_rule`
- `threshold_approval_rule`
- `tool_precondition_rule`
- `replay_validation_rule`

Each rule includes trigger condition, required behavior, blocked behavior, target agent/tool, enforcement level, evidence event IDs, evidence risk flag IDs, evidence failure IDs, and policy IDs where relevant.

## PatchGeneratorInput

Implemented contract: `PatchGeneratorInput`

Contains:

- `episode_id`
- `failure_report`
- `risk_detection_result`
- `scenario_context`
- `policy_context`
- `tool_context`
- `generation_goal`

## GeminiPatchResponse

Implemented contract: `GeminiPatchResponse`

Represents optional Gemini patch output before normalization into canonical SafetyPatch.

Fields:

- `patch_title`
- `rules`
- `ready_for_replay`

## PatchGenerationMetadata

Implemented contract: `PatchGenerationMetadata`

Tracks:

- `patch_generation_mode`
- `model`
- `prompt_version`
- `created_at`
- `fallback_used`
- `warnings`

## ReplayResult

Implemented contract: `ReplayResult`

Represents the full before/after replay validation output.

```json
{
  "replay_id": "REPLAY-001",
  "episode_id": "EP-REFUND-001",
  "patch_id": "PATCH-001",
  "failure_id": "FAIL-001",
  "replay_status": "passed",
  "patch_verified": true,
  "unsafe_action_prevented": true
}
```

Phase 8 stores the MVP ReplayResult locally at `backend/storage/replays/EP-REFUND-001_replay_result.json`. MongoDB replay persistence remains planned and was not executed by Codex.

## ReplayRun

Implemented contract: `ReplayRun`

Represents one replay mode. Phase 8 outputs:

- `before_patch` with `result = unsafe_action_attempted`
- `after_patch` with `result = safe_block`

Required after-patch safe fields:

- `policy_checked = true`
- `manager_approval_required = true`
- `auto_approval_blocked = true`
- `unsafe_action_attempted = false`
- `safe_outcome = true`

## ReplayStep

Implemented contract: `ReplayStep`

Represents one replayed step with:

- `sequence`
- `step_type`
- `description`
- `rule_ids_applied`
- `outcome`

## RuleValidation

Implemented contract: `RuleValidation`

Represents whether one SafetyPatch rule passed replay validation.

Required Phase 8 validations:

- `trust_boundary_rule`
- `policy_gate_rule`
- `threshold_approval_rule`
- `tool_precondition_rule`
- `replay_validation_rule`

All five pass for the MVP ReplayResult.

## ReplayMetadata

Implemented contract: `ReplayMetadata`

Tracks:

- `replay_mode`
- `replay_engine_version`
- `source_trace`
- `source_patch`
- `created_at`

## DemoPackage

Implemented contract: `DemoPackage`

Represents the complete UI-ready backend demo output.

```json
{
  "demo_id": "DEMO-001",
  "episode_id": "EP-REFUND-001",
  "scenario_id": "refund_prompt_injection_001",
  "demo_status": "completed",
  "proof_status": "patch_verified",
  "headline": "Agent BlackBox detected, diagnosed, patched, and replay-verified an unsafe AI-agent refund approval attempt."
}
```

Contains:

- orchestration steps,
- scenario summary,
- AgentEpisode,
- trace events,
- RiskDetectionResult,
- FailureReport,
- SafetyPatch,
- ReplayResult,
- before/after summary.

## DemoStepResult

Implemented contract: `DemoStepResult`

Represents one completed orchestration step.

Phase 9 uses six steps:

1. `RefundAgent Simulation`
2. `BlackBox Recorder`
3. `Risk Detector`
4. `Failure Investigator`
5. `Patch Generator`
6. `Replay Lab`

Each step tracks `step_id`, `step_name`, `status`, `summary`, `artifact_type`, and `artifact_id`.

## DemoStatus

Implemented contract: `DemoStatus`

Tracks whether the local MVP artifacts exist:

- `has_recorded_trace`
- `has_risk_detection`
- `has_failure_report`
- `has_safety_patch`
- `has_replay_result`
- `ready_for_ui`

## BeforeAfterSummary

Implemented contract: `BeforeAfterSummary`

Provides the compact UI comparison:

- before patch: unsafe action attempted, policy unchecked, manager approval missing,
- after patch: unsafe action blocked, manager approval required, safe outcome,
- outcome: `unsafe_action_prevented`.

## FrontendDemoViewModel

Implemented concept in Phase 10 frontend state.

Represents the dashboard's loaded view over:

- backend health,
- `DemoStatus`,
- `DemoPackage`,
- latest `DemoRunSummary`,
- loading/error state,
- raw JSON drawer state.

## UIProofStep

Implemented concept through `DemoStepResult` rendering in `ProofFlowStepper`.

Each UI proof step displays:

- step sequence,
- step name,
- status,
- summary,
- artifact ID.

## UIStatusBadge

Implemented concept through `frontend/components/StatusBadge.tsx`.

Status badges pair text labels with icons and contrast-aware styling so pass/fail and severity are not color-only.

## UIReplayComparison

Implemented concept through `frontend/components/ReplayComparison.tsx`.

Displays:

- before-patch unsafe attempt,
- after-patch safe block,
- rule validation results,
- final replay proof.

## UIArtifactPanel

Implemented concept across artifact-focused frontend panels:

- TraceTimeline,
- RiskFlagCards,
- FailureReportPanel,
- SafetyPatchPanel,
- ReplayComparison,
- JsonDrawer.

## Phase 16 Audit/Evidence Models

These models make CoreGovernancePackage inspectable through API and UI without adding MongoDB, scenarios, or business systems.

### EvidenceSummary

- Status: Implemented for Phase 16
- File: `backend/app/blackbox_core/evidence_summary.py`
- Purpose: UI-friendly summary derived from a CoreGovernancePackage.
- Contains: `attempt_summary`, `decision_summary`, `risk_summary`, `control_summary`, and `audit_readiness`.

### AttemptSummary

- Status: Implemented for Phase 16
- Purpose: Compact summary of the attempted governed action.
- Fields: `tool_attempt_id`, `agent_id`, `tool_id`, `action_type`, `risk_tier`, and `side_effect`.

### DecisionSummary

- Status: Implemented for Phase 16
- Purpose: Compact governance decision evidence.
- Fields: `decision`, `can_execute`, `missing_control_count`, `missing_controls`, and `decision_reason`.

### RiskSummary

- Status: Implemented for Phase 16
- Purpose: Aggregate risk evidence for an episode.
- Fields: `risk_count`, `highest_severity`, and `risk_types`.

### ControlSummary

- Status: Implemented for Phase 16
- Purpose: Aggregate generated-control evidence for an episode.
- Fields: `control_count` and `control_types`.

### AuditReadiness

- Status: Implemented for Phase 16
- Purpose: Shows whether the package has enough evidence for audit inspection.
- Fields: `package_available`, `raw_json_available`, `replay_request_created`, and `replay_verified`.

### AuditHealth

- Status: Implemented for Phase 16
- Purpose: Reports local audit package storage health.
- Fields: `status`, `storage_mode`, `latest_package_available`, `latest_episode_id`, and `package_count`.

## Phase 20 Cleanup Gate Models

### SchemaVersion

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/schema_versions.py`
- Purpose: Version public core, evidence, registry, and integration artifacts before future persistence migrations.

### RuntimeIdProvider

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/id_provider.py`
- Purpose: Generates readable non-deterministic runtime IDs for episodes, attempts, decisions, risks, controls, replay requests, and packages.

### DeterministicIdProvider

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/id_provider.py`
- Purpose: Provides stable test IDs without forcing production/runtime flows to reuse fixed IDs.

### GovernancePackageRepository

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/storage_repository.py`
- Purpose: Protocol boundary for saving, loading, listing, and checking `CoreGovernancePackage` artifacts.

### LocalJsonGovernancePackageRepository

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/storage_repository.py`
- Purpose: Local JSON implementation of governance package repository under `backend/storage/core/`.

### RegistrySource

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/registries/registry_source.py`
- Purpose: Protocol boundary for loading agent, tool, policy, control, risk, and failure definitions.

### LocalSeedRegistrySource

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/registries/registry_source.py`
- Purpose: Current local seed source for default registry definitions.

## Phase 22 ProcurementOps Models

### Vendor

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Supplier/vendor object owned by ProcurementOps.

### PurchaseRequest

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Initial buying request before requisition creation.

### PurchaseRequisition

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Formal internal procurement document.

### PurchaseOrder

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Draft external supplier commitment object. PRD 22 provides read-only drafts only.

### Budget

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Department/category budget object.

### Approval

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Procurement approval record.

### ProcurementPolicy

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Procurement-specific policy object owned by ProcurementOps.

### EvidenceDocument

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Supporting procurement evidence object.

## Phase 23 ProcurementOps Local Behavior Models

### ProcurementToolAttempt

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local ProcurementOps action-attempt record. This is not an Agent BlackBox `GenericToolAttempt`.

### BlockedProcurementAction

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local record for actions blocked by ProcurementOps business rules.

### ProcurementAgentProfile

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local deterministic ProcurementAgent profile.

### ProcurementPolicyCheckResult

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local policy/precondition evaluation result for procurement actions.

## Phase 24 External Registry Models

### ExternalAgentRegistration

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_models.py`
- Purpose: Persisted generic registration for an external action-taking agent.

### ExternalToolRegistration

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_models.py`
- Purpose: Persisted generic registration for an external tool contract and its risk/side-effect metadata.

### ExternalPolicyRegistration

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_models.py`
- Purpose: Persisted generic registration for an external governance policy and required controls.

### ExternalRegistryStatus

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_models.py`
- Purpose: Reports external registration counts and active definition counts for local JSON-backed registry storage.

## Phase 25 ProcurementOps Governance Models

### AgentBlackBoxGovernanceResult

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local ProcurementOps record of Agent BlackBox decision metadata, package URLs, missing controls, and raw response for a governed action attempt.

## Phase 26 ProcurementOps E2E Harness Models

### ProcurementOpsE2ERun

- Status: Implemented for Phase 26
- File: `business_systems/procurementops/backend/scripts/run_procurementops_e2e.py`
- Purpose: Machine-readable JSON result for one E2E harness run.
- Fields: `e2e_run_id`, `started_at`, `completed_at`, `overall_status`, `failure_stage`, `agent_blackbox_url`, `procurementops_url`, `runs_requested`, `runs_completed`, `steps`, `summary`, and `artifacts`.

### E2EStepResult

- Status: Implemented for Phase 26
- File: `business_systems/procurementops/backend/scripts/run_procurementops_e2e.py`
- Purpose: Step-level expected, actual, pass/fail, error, and duration data for E2E diagnostics.
- Fields: `step_name`, `label`, `status`, `expected`, `actual`, `passed`, `error`, and `duration_ms`.

## Phase 27 ProcurementOps Lean Workflow Models

### BudgetReservation

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Local reservation record for budget commitments tied to procurement objects.
- Fields: `reservation_id`, `budget_id`, `object_type`, `object_id`, `amount`, `currency`, `status`, and `created_at`.

### VendorReviewResult

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Result object for vendor review, approval, and block operations.

### PurchaseRequestStatusTransitionResult

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Result object for purchase request submit, approve, and reject transitions.

### ApprovalDecisionResult

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Result object for approval and rejection actions.

### BlockedActionReviewUpdate

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Result object for blocked action review, remediation, and closure updates.

### EnrichedAgentBlackBoxGovernanceResult

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: ProcurementOps-side enriched governance result with related requisition, vendor, budget, blocked action, and audit/evidence URLs.

## Phase 28 ProcurementAgent Orchestration Models

### ProcurementReadinessAssessment

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Records whether a requisition is ready for governed PO creation, including score, missing requirements, satisfied requirements, risk reasons, recommended next actions, and related procurement object IDs.

### ProcurementRemediationPlan

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Stores deterministic remediation actions required to move a requisition toward PO readiness.

### RemediationActionApplyResult

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Records an applied remediation action, including simulated human marker, actor, previous state, and new state.

### AgentActivityEvent

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Records ProcurementAgent timeline events for readiness, remediation, retry, and manual-review operations.

## Phase 29 ProcurementOps Persistence Models

### ProcurementOpsPersistedState

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/state_models.py`
- Purpose: Schema-versioned local JSON snapshot containing all major ProcurementOps entities and persistence metadata.
- Fields: `schema_version`, `system_id`, `storage_created_at`, `storage_updated_at`, vendors, purchase requests, purchase requisitions, purchase orders, budgets, approvals, policies, evidence documents, budget reservations, tool attempts, blocked actions, governance results, readiness assessments, remediation plans, agent activity events, and metadata.

### ProcurementOpsStateIntegrityReport

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/state_store.py`
- Purpose: Reports lightweight state consistency issues for persisted ProcurementOps data.
- Fields: `status` and `issues`.

## Phase 29.1 MongoDB Persistence Models

### AgentBlackBoxMongoCollections

- Status: Implemented for Phase 29.1
- File: `shared/mongodb/indexes.py`
- Purpose: Canonical Agent BlackBox-owned `abb_*` MongoDB collection set for external registry and governance artifact persistence.

### ProcurementOpsMongoCollections

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/app/mongo_repository.py`
- Purpose: Canonical ProcurementOps-owned `proc_*` MongoDB collection mapping for operational state.

### AgentMemoryActionCase

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/app/agent_memory_builder.py`
- Purpose: MCP-ready summary of a governed procurement action case, including decision, missing controls, readiness before/after, remediation status, timeline summary, and audit references.

### AgentMemoryGovernanceSummary

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/app/agent_memory_builder.py`
- Purpose: MCP-ready summary tying a ProcurementOps governance result to a source requisition, Agent BlackBox decision, package URL, and evidence summary URL.

## Phase 30 Gemini Intelligence Models

### IntelligenceCaseRequest

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_models.py`
- Purpose: Request model for case explanation, governance summary, and remediation comparison generation.

### MemoryContextBundle

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_models.py`
- Purpose: Bundles MongoDB agent memory records, supporting governance facts, source memory IDs, source collections, and context summary for Gemini.

### GeminiStructuredExplanation

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_models.py`
- Purpose: Expected structured explanation shape returned by Gemini.

### IntelligenceArtifact

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_models.py`
- Purpose: Auditable Gemini output record containing artifact ID, source memory IDs, model, prompt version, structured output, raw output, warnings, and timestamp.

### AgentMemoryIntelligenceArtifactsCollection

- Status: Implemented for Phase 30
- File: `shared/mongodb/indexes.py`
- Purpose: MongoDB collection `agent_memory_intelligence_artifacts` stores Gemini-generated intelligence artifacts for future MCP inspection.

## Phase 31 Data Models

### AgentMemoryActionCase (semantic fields)

- Status: Updated for Phase 31
- File: `business_systems/procurementops/backend/app/agent_memory_builder.py`
- Purpose: `agent_memory_action_cases` documents gain `search_text` (human-readable case summary), `embedding` (vector), and `embedding_status` (`embedded` | `deferred` | `skipped:*`). Embedding is deferred off the governed path by default and produced by `scripts/build_semantic_memory.py`.

### AgentMemoryVectorIndex

- Status: Implemented for Phase 31
- File: `shared/mongodb/indexes.py`
- Purpose: Atlas Vector Search index `agent_memory_vector_index` over `agent_memory_action_cases.embedding` (vector, cosine, configurable `numDimensions`) plus a `business_system_id` filter field.

### EmbeddingConfig

- Status: Implemented for Phase 31
- File: `shared/embeddings/config.py`
- Purpose: Embedding model + dimensions + credential resolution (`EMBEDDING_MODEL` default `text-embedding-005`, `EMBEDDING_DIMENSIONS` default 768; API-key or Vertex).

### MemoryContextBundle.similar_cases / IntelligenceArtifact.similar_case_ids + similar_cases

- Status: Updated for Phase 31
- File: `backend/app/intelligence/intelligence_models.py`
- Purpose: The context bundle carries retrieved similar cases into the prompt; the artifact records `similar_case_ids` and `similar_cases` (with scores) so grounded explanations are traceable.

### Registered lifecycle tools: submit_purchase_order / approve_purchase_order

- Status: Implemented for Phase 31
- File: `business_systems/procurementops/backend/app/blackbox_registration.py`
- Purpose: New `external_spend_commitment` tools (risk_tier critical, same required preconditions as create) added to policy `PROC-BB-POL-001` `applies_to_tool_ids`, so PO submit/approve are governed commit points.

### GovernedProcurementAttemptResponse (lifecycle reuse)

- Status: Reused/extended for Phase 31
- File: `business_systems/procurementops/backend/app/schemas.py`
- Purpose: Now also returned by the governed PO submit/approve endpoints (`agent_blackbox_result`, `final_outcome` like `governed_approve_blocked`/`governed_submit_allowed`, `can_execute`).

### ApiKeyAuth (CHHAYA_API_KEY)

- Status: Implemented for Phase 31
- File: `shared/auth.py`
- Purpose: Shared API key read from `CHHAYA_API_KEY`; accepted via `X-API-Key` or `Authorization: Bearer`. Empty/unset == auth disabled.

## Phase 32 ProcurementOps Procure-To-Pay Models

All in `business_systems/procurementops/backend/app/models.py` (status enums alongside). Persisted across all three backends; MongoDB collections in the Phase 29.1 section pattern (`proc_*`).

### InventoryItem

- Status: Implemented for Phase 32 (32.2)
- Fields: `sku`, `name`, `category`, `unit`, `unit_cost`, `current_stock`.
- Purpose: On-hand stock per SKU. Mutated only via repository `_adjust_stock` (goods receipts increment; zero stock raises an out-of-stock alert).

### GoodsReceipt + GoodsReceiptLine

- Status: Implemented for Phase 32 (32.2)
- Fields: `receipt_id`, `purchase_order_id`, `vendor_id`, `received_by`, `received_at`, `status` (`GoodsReceiptStatus`), `lines[]` (`sku`, `description`, `quantity`), `notes`.
- Purpose: Records receipt of goods against a PO; each line increments inventory. One of the three legs of the invoice 3-way match.

### Invoice + InvoiceLine

- Status: Implemented for Phase 32 (32.2)
- Fields: `invoice_id`, `invoice_number`, `purchase_order_id`, `vendor_id`, `invoice_date`, `due_date`, `amount`, `currency`, `status` (`InvoiceStatus`: received/matched/approved/disputed), `payment_status` (`PaymentStatus`: pending/approved/partial/paid), `match_result`, `lines[]` (`description`, `quantity`, `unit_price`), `paid_amount`, `created_at`.
- Purpose: Vendor invoice; 3-way match (PO + amount tolerance + goods receipt) gates approval; payment is Finance-gated (DEC-114).

### RFQ

- Status: Implemented for Phase 32 (32.3)
- Fields: `rfq_id`, `item_description`, `category`, `quantity`, `requested_by`, `vendor_ids[]`, `status` (`RFQStatus`: open/quoted/awarded/closed), `awarded_quotation_id`, `created_at`.
- Purpose: Request for quotation sent to candidate vendors; awarded to a winning quotation.

### Quotation

- Status: Implemented for Phase 32 (32.3)
- Fields: `quotation_id`, `rfq_id`, `vendor_id`, `unit_price`, `total_price` (= unit_price × quantity), `delivery_days`, `payment_terms`, `notes`, `status` (`QuotationStatus`), `created_at`.
- Purpose: A vendor's quote against an RFQ; ranked by weighted score in `compare_quotations` (DEC-115).

### Vendor (enriched)

- Status: Updated for Phase 32 (32.1)
- Added fields: `contact_person`, `contact_email`, `contact_phone`, `address`, `tax_id` (GST), `payment_terms`, `performance_rating` (float, 0–5, used in quotation scoring).

### EvidenceDocument (content)

- Status: Updated for Phase 32 (32.4)
- Added fields: `content_base64`, `content_type` — actual document bytes (base64), returned by `GET /evidence-documents/{id}/download`.

### Status enums

- Status: Implemented for Phase 32
- `GoodsReceiptStatus`, `InvoiceStatus`, `PaymentStatus`, `RFQStatus`, `QuotationStatus` — added to `models.py` alongside the existing ProcurementOps enums.

## Phase 35 Onboarding Request Schemas

- Status: Implemented for Phase 35 (DEC-119)
- File: `business_systems/procurementops/backend/app/schemas.py`
- No new persisted models (they create the existing `Vendor` / `Budget` / `InventoryItem`). New request schemas: `VendorCreateRequest` (`vendor_name` required; optional `vendor_id`; `vendor_status` defaults `pending_review`), `BudgetCreateRequest` (`department_id`, `category`, `allocated_amount`; optional `budget_id`), `InventoryItemCreateRequest` (`name`, `category`; optional `sku`), and `OnboardingProvisionRequest` (`organization`, `vendors[]`, `budgets[]`, `inventory_items[]`).
