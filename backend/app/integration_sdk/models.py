"""Integration SDK models for Agent BlackBox."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.blackbox_core.control_engine import SafetyControl
from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.policy_evaluator import GenericGovernancePolicy
from backend.app.blackbox_core.risk_engine import RiskSignal
from backend.app.blackbox_core.schema_versions import (
    INTEGRATION_REQUEST_SCHEMA_VERSION,
    INTEGRATION_RESPONSE_SCHEMA_VERSION,
)


IntegrationType = Literal[
    "business_system_adapter",
    "tool_guardrail_wrapper",
    "custom_agent_runtime",
    "manual_test_client",
]
IntegrationMode = Literal["business_adapter", "tool_guardrail", "hybrid"]
RecommendedAction = Literal[
    "execute",
    "execute_with_warning",
    "do_not_execute_tool_call",
    "request_human_review",
    "collect_missing_evidence",
    "check_policy_first",
    "register_tool_first",
]


class IntegrationSource(CoreModel):
    integration_id: str
    integration_name: str
    integration_type: IntegrationType
    source_system: str
    status: Literal["active", "inactive", "archived"]


class BusinessAdapterManifest(CoreModel):
    adapter_id: str
    adapter_name: str
    adapter_type: Literal["business_system_adapter"]
    business_system_id: str
    supported_object_types: list[str] = Field(default_factory=list)
    supported_action_types: list[str] = Field(default_factory=list)
    supported_tool_ids: list[str] = Field(default_factory=list)
    risk_tiers_supported: list[Literal["low", "medium", "high", "critical"]] = Field(default_factory=list)


class ToolGuardrailManifest(CoreModel):
    guardrail_id: str
    target_api: str
    wrapped_tools: list[str] = Field(default_factory=list)
    default_action_type: str
    requires_pre_execution_evaluation: bool


class GuardrailEvaluationRequest(CoreModel):
    schema_version: str = INTEGRATION_REQUEST_SCHEMA_VERSION
    request_id: str
    integration_id: str
    integration_mode: IntegrationMode = "tool_guardrail"
    agent: dict[str, Any] = Field(default_factory=dict)
    tool_attempt: GenericToolAttempt
    context_snapshot: ContextSnapshot | None = None
    policy_overrides: list[GenericGovernancePolicy] = Field(default_factory=list)


class GuardrailEvaluationResponse(CoreModel):
    schema_version: str = INTEGRATION_RESPONSE_SCHEMA_VERSION
    request_id: str
    episode_id: str
    tool_attempt_id: str
    decision: str
    decision_reason: str
    missing_controls: list[str] = Field(default_factory=list)
    risk_signals: list[RiskSignal] = Field(default_factory=list)
    safety_controls: list[SafetyControl] = Field(default_factory=list)
    governance_package_id: str
    package_url: str | None = None
    evidence_summary_url: str | None = None
    recommended_action: RecommendedAction
    can_execute: bool


class ExternalToolAttemptSubmission(CoreModel):
    integration_id: str
    integration_mode: IntegrationMode = "tool_guardrail"
    tool_attempt: GenericToolAttempt
    context_snapshot: ContextSnapshot | None = None


class AdapterRegistrationRequest(CoreModel):
    manifest: BusinessAdapterManifest
    integration_source: IntegrationSource | None = None
    api_key_label: str | None = None


class AdapterRegistrationResponse(CoreModel):
    adapter_id: str
    registration_status: Literal["accepted"]
    message: str
    stored: bool = False
