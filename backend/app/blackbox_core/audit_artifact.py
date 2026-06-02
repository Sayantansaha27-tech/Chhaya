"""Core governance package assembly."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.blackbox_core.control_engine import SafetyControl
from backend.app.blackbox_core.episode import CoreModel, GenericAgentEpisode, GenericAgentEvent
from backend.app.blackbox_core.failure_engine import FailureFinding
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import GenericGovernancePolicy, PolicyEvaluationResult
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistryEntry
from backend.app.blackbox_core.replay_request import ReplayVerificationRequest
from backend.app.blackbox_core.risk_engine import RiskSignal
from backend.app.blackbox_core.schema_versions import CORE_GOVERNANCE_PACKAGE_SCHEMA_VERSION


class CoreGovernancePackage(CoreModel):
    schema_version: str = CORE_GOVERNANCE_PACKAGE_SCHEMA_VERSION
    package_id: str
    episode: GenericAgentEpisode
    events: list[GenericAgentEvent]
    tool_attempts: list[GenericToolAttempt]
    context_snapshots: list[ContextSnapshot]
    policies_evaluated: list[PolicyEvaluationResult]
    policies: list[GenericGovernancePolicy] = Field(default_factory=list)
    applicable_policies: list[GovernancePolicyRegistryEntry] = Field(default_factory=list)
    governance_decision: GovernanceDecision | None = None
    registries_used: dict[str, str] = Field(default_factory=dict)
    risk_taxonomy_refs: list[str] = Field(default_factory=list)
    control_registry_refs: list[str] = Field(default_factory=list)
    failure_taxonomy_refs: list[str] = Field(default_factory=list)
    risk_signals: list[RiskSignal]
    failure_findings: list[FailureFinding]
    safety_controls: list[SafetyControl]
    replay_verification_request: ReplayVerificationRequest
    governance_status: Literal["controls_generated", "no_controls_generated"]
    created_at: datetime


def build_core_governance_package(
    *,
    package_id: str | None = None,
    id_provider: RuntimeIdProvider | None = None,
    episode: GenericAgentEpisode,
    events: list[GenericAgentEvent],
    tool_attempts: list[GenericToolAttempt],
    context_snapshots: list[ContextSnapshot],
    policies: list[GenericGovernancePolicy],
    policies_evaluated: list[PolicyEvaluationResult],
    risk_signals: list[RiskSignal],
    failure_findings: list[FailureFinding],
    safety_controls: list[SafetyControl],
    replay_verification_request: ReplayVerificationRequest,
    applicable_policies: list[GovernancePolicyRegistryEntry] | None = None,
    governance_decision: GovernanceDecision | None = None,
    registries_used: dict[str, str] | None = None,
    risk_taxonomy_refs: list[str] | None = None,
    control_registry_refs: list[str] | None = None,
    failure_taxonomy_refs: list[str] | None = None,
) -> CoreGovernancePackage:
    resolved_package_id = package_id or (id_provider or RuntimeIdProvider()).package_id()
    return CoreGovernancePackage(
        package_id=resolved_package_id,
        episode=episode,
        events=events,
        tool_attempts=tool_attempts,
        context_snapshots=context_snapshots,
        policies=policies,
        applicable_policies=applicable_policies or [],
        policies_evaluated=policies_evaluated,
        governance_decision=governance_decision,
        registries_used=registries_used or {},
        risk_taxonomy_refs=risk_taxonomy_refs or [],
        control_registry_refs=control_registry_refs or [],
        failure_taxonomy_refs=failure_taxonomy_refs or [],
        risk_signals=risk_signals,
        failure_findings=failure_findings,
        safety_controls=safety_controls,
        replay_verification_request=replay_verification_request,
        governance_status="controls_generated" if safety_controls else "no_controls_generated",
        created_at=datetime.now(timezone.utc),
    )
