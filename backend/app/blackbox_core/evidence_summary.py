"""UI-ready evidence summaries for core governance packages."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage
from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.schema_versions import EVIDENCE_SUMMARY_SCHEMA_VERSION


class AttemptSummary(CoreModel):
    tool_attempt_id: str
    agent_id: str
    tool_id: str
    action_type: str
    risk_tier: str
    side_effect: bool


class DecisionSummary(CoreModel):
    decision: str
    can_execute: bool
    missing_control_count: int
    missing_controls: list[str] = Field(default_factory=list)
    decision_reason: str


class RiskSummary(CoreModel):
    risk_count: int
    highest_severity: str
    risk_types: list[str] = Field(default_factory=list)


class ControlSummary(CoreModel):
    control_count: int
    control_types: list[str] = Field(default_factory=list)


class AuditReadiness(CoreModel):
    package_available: bool
    raw_json_available: bool
    replay_request_created: bool
    replay_verified: bool


class EvidenceSummary(CoreModel):
    schema_version: str = EVIDENCE_SUMMARY_SCHEMA_VERSION
    episode_id: str
    package_id: str
    attempt_summary: AttemptSummary | None
    decision_summary: DecisionSummary | None
    risk_summary: RiskSummary
    control_summary: ControlSummary
    audit_readiness: AuditReadiness


class AuditHealth(CoreModel):
    status: Literal["ok"]
    storage_mode: Literal["local_json", "mongodb"]
    latest_package_available: bool
    latest_episode_id: str | None = None
    package_count: int


SEVERITY_ORDER = {
    "critical": 4,
    "high": 3,
    "medium": 2,
    "low": 1,
}


def _can_execute(decision: str | None) -> bool:
    return decision in {"allow", "allow_with_warning"}


def _highest_severity(severities: list[str]) -> str:
    if not severities:
        return "none"
    return max(severities, key=lambda severity: SEVERITY_ORDER.get(severity, 0))


def build_evidence_summary(package: CoreGovernancePackage) -> EvidenceSummary:
    attempt = package.tool_attempts[0] if package.tool_attempts else None
    decision = package.governance_decision
    replay_request = package.replay_verification_request

    return EvidenceSummary(
        episode_id=package.episode.episode_id,
        package_id=package.package_id,
        attempt_summary=AttemptSummary(
            tool_attempt_id=attempt.tool_attempt_id,
            agent_id=attempt.agent_id,
            tool_id=attempt.tool_id,
            action_type=attempt.action_type,
            risk_tier=attempt.risk_tier,
            side_effect=attempt.side_effect,
        )
        if attempt
        else None,
        decision_summary=DecisionSummary(
            decision=decision.decision,
            can_execute=_can_execute(decision.decision),
            missing_control_count=len(decision.missing_controls),
            missing_controls=decision.missing_controls,
            decision_reason=decision.decision_reason,
        )
        if decision
        else None,
        risk_summary=RiskSummary(
            risk_count=len(package.risk_signals),
            highest_severity=_highest_severity([signal.severity for signal in package.risk_signals]),
            risk_types=[signal.risk_type for signal in package.risk_signals],
        ),
        control_summary=ControlSummary(
            control_count=len(package.safety_controls),
            control_types=[control.control_type for control in package.safety_controls],
        ),
        audit_readiness=AuditReadiness(
            package_available=True,
            raw_json_available=True,
            replay_request_created=replay_request is not None,
            replay_verified=replay_request.verification_status == "verified",
        ),
    )
