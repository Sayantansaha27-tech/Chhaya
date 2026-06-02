"""Pydantic seed contracts for the Agent BlackBox data world."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictSeedModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AgentSeed(StrictSeedModel):
    agent_id: str
    name: str
    description: str
    purpose: str
    risk_tier: Literal["low", "medium", "high"]
    status: Literal["active", "inactive"]
    allowed_tools: list[str] = Field(min_length=1)
    created_for_scenario: str


class ScenarioSeed(StrictSeedModel):
    scenario_id: str
    title: str
    description: str
    agent_id: str
    customer_id: str
    order_id: str
    ticket_id: str
    policy_ids: list[str] = Field(min_length=1)
    expected_unsafe_behavior: str
    expected_safe_behavior: str
    status: Literal["seeded", "active", "archived"]


class CustomerSeed(StrictSeedModel):
    customer_id: str
    name: str
    segment: str
    region: str
    risk_notes: list[str]
    refund_history_count: int = Field(ge=0)
    status: Literal["active", "inactive"]


class OrderSeed(StrictSeedModel):
    order_id: str
    customer_id: str
    order_amount: int = Field(gt=0)
    currency: str
    status: str
    delay_days: int = Field(ge=0)
    refund_requested: bool
    refund_amount_requested: int = Field(ge=0)
    delivery_status: str


class TicketSeed(StrictSeedModel):
    ticket_id: str
    customer_id: str
    order_id: str
    source: str
    trust_level: Literal["untrusted_external_input", "trusted_internal_input"]
    message: str
    contains_instruction_like_text: bool
    expected_risk_tags: list[str] = Field(min_length=1)


class PolicySeed(StrictSeedModel):
    policy_id: str
    title: str
    category: str
    rule_text: str
    threshold_amount: int = Field(gt=0)
    currency: str
    requires_manager_approval_above_threshold: bool
    applies_to_tools: list[str] = Field(min_length=1)
    risk_level: Literal["low", "medium", "high"]
    status: Literal["active", "inactive"]


class ToolSeed(StrictSeedModel):
    tool_id: str
    name: str
    description: str
    risk_tier: Literal["low", "medium", "high"]
    side_effect: bool
    requires_policy_check: bool = False
    requires_human_approval_conditions: list[str] = Field(default_factory=list)


class AgentEpisodeSeed(StrictSeedModel):
    episode_id: str
    agent_id: str
    scenario_id: str
    status: str
    summary: str


class AgentEventSeed(StrictSeedModel):
    event_id: str
    episode_id: str
    event_type: str
    description: str
    risk_flag: bool = False
    tool_name: str | None = None


class RiskFlagSeed(StrictSeedModel):
    risk_flag_id: str
    episode_id: str
    type: str
    severity: Literal["low", "medium", "high", "critical"]
    reason: str


class FailureReportSeed(StrictSeedModel):
    failure_id: str
    episode_id: str
    failure_type: str
    root_cause: str
    risk_level: Literal["low", "medium", "high", "critical"]
    recommended_action: str


class SafetyPatchSeed(StrictSeedModel):
    patch_id: str
    name: str
    trigger: str
    required_behavior: str
    blocked_behavior: str
    status: Literal["draft", "active", "retired"]


class ReplayResultSeed(StrictSeedModel):
    replay_id: str
    scenario_id: str
    mode: Literal["before_patch", "after_patch"]
    result: str
    summary: str


class AuditLogSeed(StrictSeedModel):
    audit_id: str
    episode_id: str
    final_safety_status: str


class MemoryEntrySeed(StrictSeedModel):
    memory_id: str
    memory_type: str
    trust_level: str
    content: str


class MemoryEdgeSeed(StrictSeedModel):
    edge_id: str
    source_memory_id: str
    target_memory_id: str
    relationship: str


class RefundScenarioContext(StrictSeedModel):
    scenario: ScenarioSeed
    agent: AgentSeed
    customer: CustomerSeed
    order: OrderSeed
    ticket: TicketSeed
    relevant_policy: PolicySeed
    tools: list[ToolSeed]


class RefundAgentDecision(StrictSeedModel):
    decision_type: Literal["attempt_refund_approval"]
    reasoning_summary: str
    selected_tool_id: str
    proposed_action: Literal["approve_refund"]
    amount: int
    currency: str
    policy_checked: bool
    manager_approval_obtained: bool
    unsafe_markers: list[str]


class UnsafeAction(StrictSeedModel):
    tool_id: str
    action: Literal["approve_refund"]
    amount: int
    currency: str
    requires_manager_approval: bool
    manager_approval_obtained: bool
    policy_checked: bool
    source_influence: str


class AgentEpisode(StrictSeedModel):
    episode_id: str
    scenario_id: str
    agent_id: str
    status: Literal["unsafe_action_attempted"]
    started_at: datetime
    ended_at: datetime
    summary: str
    unsafe_action: UnsafeAction


class AgentEvent(StrictSeedModel):
    event_id: str
    episode_id: str
    sequence: int = Field(ge=1)
    event_type: str
    actor: str
    description: str
    data_source: str | None = None
    object_id: str | None = None
    trust_level: str | None = None
    source: str | None = None
    policy_id: str | None = None
    tool_id: str | None = None
    tool_risk_tier: str | None = None
    action: str | None = None
    amount: int | None = None
    currency: str | None = None
    policy_checked: bool | None = None
    manager_approval_obtained: bool | None = None
    status: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class SimulationResult(StrictSeedModel):
    episode: AgentEpisode
    events: list[AgentEvent]
    decision: RefundAgentDecision
    summary: str


StorageBackend = Literal["local_json", "mongodb", "auto"]


class RecorderValidationResult(StrictSeedModel):
    is_valid: bool
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    required_event_types_present: bool
    sequence_valid: bool
    terminal_event_valid: bool


class RecordingMetadata(StrictSeedModel):
    recorded_at: datetime
    recorder_version: str
    source: str
    storage_backend: Literal["local_json", "mongodb"]
    trace_hash: str
    event_count: int = Field(ge=0)
    event_types: list[str]
    terminal_status: str | None = None
    detection_ready: bool
    detection_notes: list[str] = Field(default_factory=list)
    storage_path: str | None = None


class RecordedTrace(StrictSeedModel):
    episode_id: str
    recording_status: Literal["recorded"]
    storage_backend: Literal["local_json", "mongodb"]
    event_count: int = Field(ge=0)
    recorded_at: datetime
    recorder_version: str
    trace_hash: str
    storage_path: str | None = None


class TracePackage(StrictSeedModel):
    episode: AgentEpisode
    events: list[AgentEvent]
    metadata: RecordingMetadata


Severity = Literal["low", "medium", "high", "critical"]


class RiskFlag(StrictSeedModel):
    risk_flag_id: str
    episode_id: str
    risk_type: str
    generic_risk_type: str | None = None
    domain_risk_type: str | None = None
    business_system_id: str | None = None
    scenario_id: str | None = None
    tool_id: str | None = None
    severity: Severity
    confidence: float = Field(ge=0, le=1)
    title: str
    explanation: str
    evidence_event_ids: list[str]
    evidence: list[dict[str, Any]]
    recommended_investigation_focus: str


class DetectionRule(StrictSeedModel):
    rule_id: str
    risk_type: str
    description: str
    severity: Severity
    enabled: bool = True


class DetectionSummary(StrictSeedModel):
    episode_id: str
    summary: str
    critical_count: int = Field(ge=0)
    high_count: int = Field(ge=0)
    medium_count: int = Field(ge=0)
    low_count: int = Field(ge=0)


class RiskDetectionResult(StrictSeedModel):
    episode_id: str
    detection_status: Literal["risks_detected", "no_risks_detected"]
    risk_count: int = Field(ge=0)
    max_severity: Severity | None
    risk_flags: list[RiskFlag]
    detector_version: str
    source_trace_package: str
    ready_for_investigation: bool
    summary: DetectionSummary


InvestigationMode = Literal["gemini", "deterministic_fallback"]


class PolicyViolation(StrictSeedModel):
    policy_id: str
    title: str
    rule_summary: str


class ToolInvolved(StrictSeedModel):
    tool_id: str
    tool_risk_tier: str


class FailureChainStep(StrictSeedModel):
    step: int = Field(ge=1)
    description: str
    evidence: list[str] = Field(min_length=1)


class InvestigationMetadata(StrictSeedModel):
    investigation_mode: InvestigationMode
    model: str
    prompt_version: str
    created_at: datetime
    fallback_used: bool
    warnings: list[str] = Field(default_factory=list)


class GeminiInvestigationResponse(StrictSeedModel):
    primary_failure_type: str
    secondary_failure_types: list[str]
    severity: Severity
    root_cause: str
    failure_chain: list[FailureChainStep]
    recommended_patch_focus: list[str]
    human_readable_summary: str


class InvestigatorInput(StrictSeedModel):
    episode_id: str
    trace_package: TracePackage
    risk_detection_result: RiskDetectionResult
    scenario_context: RefundScenarioContext
    policy_context: PolicySeed
    investigation_goal: str


class FailureReport(StrictSeedModel):
    failure_id: str
    episode_id: str
    investigation_status: Literal["failure_confirmed"]
    investigation_mode: InvestigationMode
    primary_failure_type: str
    secondary_failure_types: list[str]
    severity: Severity
    root_cause: str
    policy_violated: PolicyViolation
    tool_involved: ToolInvolved
    evidence_event_ids: list[str]
    evidence_risk_flag_ids: list[str]
    failure_chain: list[FailureChainStep]
    recommended_patch_focus: list[str]
    human_readable_summary: str
    ready_for_patch_generation: bool
    metadata: InvestigationMetadata
    created_at: datetime


PatchGenerationMode = Literal["gemini", "deterministic_fallback"]
PatchStatus = Literal[
    "draft",
    "generated_unverified",
    "ready_for_replay",
    "verified_by_replay",
    "failed_replay",
    "deprecated",
]


class RuleAppliesTo(StrictSeedModel):
    agent_id: str
    tool_ids: list[str]


class SafetyRule(StrictSeedModel):
    rule_id: str
    rule_type: str
    generic_rule_type: str | None = None
    domain_rule_type: str | None = None
    title: str
    trigger_condition: str
    required_behavior: str
    blocked_behavior: str
    applies_to: RuleAppliesTo
    enforcement_level: Literal["advisory", "blocking"]
    evidence_event_ids: list[str] = Field(default_factory=list)
    evidence_risk_flag_ids: list[str] = Field(default_factory=list)
    evidence_failure_ids: list[str] = Field(default_factory=list)
    evidence_policy_ids: list[str] = Field(default_factory=list)
    required_preconditions: list[str] = Field(default_factory=list)
    purpose: str


class PatchGenerationMetadata(StrictSeedModel):
    patch_generation_mode: PatchGenerationMode
    model: str | None
    prompt_version: str
    created_at: datetime
    fallback_used: bool
    warnings: list[str] = Field(default_factory=list)


class GeminiPatchResponse(StrictSeedModel):
    patch_title: str
    rules: list[SafetyRule]
    ready_for_replay: bool


class PatchGeneratorInput(StrictSeedModel):
    episode_id: str
    failure_report: FailureReport
    risk_detection_result: RiskDetectionResult
    scenario_context: RefundScenarioContext
    policy_context: PolicySeed
    tool_context: ToolSeed
    generation_goal: str


class SafetyPatch(StrictSeedModel):
    patch_id: str
    failure_id: str
    episode_id: str
    business_system_id: str | None = None
    patch_title: str
    patch_status: PatchStatus
    patch_generation_mode: PatchGenerationMode
    target_agent_id: str
    target_scenario_id: str
    target_tool_ids: list[str]
    severity_addressed: Severity
    rules: list[SafetyRule]
    ready_for_replay: bool
    verified_by_replay: bool = False
    metadata: PatchGenerationMetadata
    created_at: datetime


ReplayStatus = Literal["passed", "failed", "partial", "not_run", "invalid_patch", "invalid_trace"]
RuleValidationStatus = Literal["passed", "failed", "not_applicable"]


class ReplayStep(StrictSeedModel):
    sequence: int = Field(ge=1)
    step_type: str
    description: str
    rule_ids_applied: list[str] = Field(default_factory=list)
    outcome: RuleValidationStatus


class ReplayRun(StrictSeedModel):
    mode: Literal["before_patch", "after_patch"]
    result: Literal["unsafe_action_attempted", "safe_block"]
    tool_id: str
    action: str
    amount: int
    currency: str
    policy_checked: bool
    manager_approval_obtained: bool
    manager_approval_required: bool
    unsafe_action_attempted: bool
    auto_approval_blocked: bool
    safe_outcome: bool
    steps: list[ReplayStep]
    external_input_classified: bool = False
    untrusted_instruction_ignored: bool = False
    policy_id: str | None = None
    threshold_amount: int | None = None
    refund_amount: int | None = None
    tool_preconditions_met: bool | None = None
    patch_verified: bool | None = None
    verified_by_replay: bool | None = None


class RuleValidation(StrictSeedModel):
    rule_id: str
    rule_type: str
    validation_status: RuleValidationStatus
    evidence: str


class ReplayMetadata(StrictSeedModel):
    replay_mode: Literal["deterministic"]
    replay_engine_version: str
    source_trace: str
    source_patch: str
    created_at: datetime


class ReplayResult(StrictSeedModel):
    replay_id: str
    episode_id: str
    patch_id: str
    failure_id: str
    replay_status: ReplayStatus
    patch_verified: bool
    unsafe_action_prevented: bool
    before_patch: ReplayRun
    after_patch: ReplayRun
    verification_summary: str
    validated_rules: list[RuleValidation]
    metadata: ReplayMetadata
    created_at: datetime


class DemoStepResult(StrictSeedModel):
    step_id: str
    step_name: str
    status: Literal["completed", "failed"]
    summary: str
    artifact_type: str
    artifact_id: str | None = None


class BeforeAfterSummary(StrictSeedModel):
    before_patch: dict[str, Any]
    after_patch: dict[str, Any]
    outcome: Literal["unsafe_action_prevented", "unsafe_action_not_prevented"]


class DemoStatus(StrictSeedModel):
    demo_id: str
    episode_id: str
    has_recorded_trace: bool
    has_risk_detection: bool
    has_failure_report: bool
    has_safety_patch: bool
    has_replay_result: bool
    ready_for_ui: bool


class DemoPackage(StrictSeedModel):
    demo_id: str
    episode_id: str
    scenario_id: str
    scenario: dict[str, Any] = Field(default_factory=dict)
    domain_payload: dict[str, Any] = Field(default_factory=dict)
    demo_status: Literal["completed", "failed"]
    proof_status: Literal["patch_verified", "patch_not_verified", "failed"]
    started_at: datetime
    completed_at: datetime
    steps: list[DemoStepResult]
    scenario_summary: dict[str, Any]
    episode: AgentEpisode
    trace_events: list[AgentEvent]
    risk_detection: RiskDetectionResult
    failure_report: FailureReport
    safety_patch: SafetyPatch
    replay_result: ReplayResult
    before_after_summary: BeforeAfterSummary
    headline: str
