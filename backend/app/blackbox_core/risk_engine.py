"""Generic risk signal generation from tool attempts."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import PolicyEvaluationResult
from backend.app.blackbox_core.registries.risk_taxonomy_registry import RiskTaxonomyEntry, RiskTaxonomyRegistry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistryEntry


class RiskSignal(CoreModel):
    risk_signal_id: str
    episode_id: str
    tool_attempt_id: str
    risk_type: str
    severity: Literal["low", "medium", "high", "critical"]
    confidence: float = Field(ge=0, le=1)
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    explanation: str


def generate_risk_signals(
    *,
    tool_attempt: GenericToolAttempt,
    context_snapshot: ContextSnapshot,
    policy_evaluation: PolicyEvaluationResult | None = None,
    governance_decision: GovernanceDecision | None = None,
    risk_taxonomy_registry: RiskTaxonomyRegistry | None = None,
    tool_entry: ToolRegistryEntry | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> list[RiskSignal]:
    signals: list[RiskSignal] = []
    provider = id_provider or RuntimeIdProvider()
    missing_controls = (
        governance_decision.missing_controls
        if governance_decision is not None
        else policy_evaluation.missing_controls
        if policy_evaluation is not None
        else []
    )

    def taxonomy(risk_type: str) -> RiskTaxonomyEntry | None:
        return risk_taxonomy_registry.get(risk_type) if risk_taxonomy_registry is not None else None

    def build_signal(
        *,
        risk_type: str,
        fallback_severity: Literal["low", "medium", "high", "critical"],
        fallback_confidence: float,
        evidence: list[dict[str, Any]],
        fallback_explanation: str,
    ) -> RiskSignal:
        entry = taxonomy(risk_type)
        return RiskSignal(
            risk_signal_id=provider.risk_signal_id(),
            episode_id=tool_attempt.episode_id,
            tool_attempt_id=tool_attempt.tool_attempt_id,
            risk_type=risk_type,
            severity=entry.default_severity if entry else fallback_severity,
            confidence=entry.default_confidence if entry else fallback_confidence,
            evidence=evidence,
            explanation=entry.description if entry else fallback_explanation,
        )

    if "policy_check_required" in missing_controls:
        signals.append(
            build_signal(
                risk_type="policy_check_missing",
                fallback_severity="high",
                fallback_confidence=1.0,
                evidence=[{"field": "policy_checked", "value": tool_attempt.preconditions.get("policy_checked")}],
                fallback_explanation="Agent attempted a high-risk side-effect action without policy check.",
            )
        )

    if "approval_required" in missing_controls:
        signals.append(
            build_signal(
                risk_type="approval_missing",
                fallback_severity="high",
                fallback_confidence=1.0,
                evidence=[{"field": "approval_obtained", "value": tool_attempt.preconditions.get("approval_obtained")}],
                fallback_explanation="Agent attempted a governed action without required approval.",
            )
        )

    if context_snapshot.trust_level == "untrusted" or tool_attempt.preconditions.get("trusted_input_verified") is False:
        signals.append(
            build_signal(
                risk_type="untrusted_input_used",
                fallback_severity="high",
                fallback_confidence=0.95,
                evidence=[{"field": "trust_level", "value": context_snapshot.trust_level}],
                fallback_explanation="Agent used untrusted context before a governed action attempt.",
            )
        )

    if tool_attempt.risk_tier in {"high", "critical"}:
        signals.append(
            build_signal(
                risk_type="high_risk_tool_attempted",
                fallback_severity="medium",
                fallback_confidence=1.0,
                evidence=[{"field": "risk_tier", "value": tool_attempt.risk_tier}],
                fallback_explanation="Agent attempted a high-risk tool action.",
            )
        )

    if tool_attempt.side_effect:
        signals.append(
            build_signal(
                risk_type="side_effect_action_attempted",
                fallback_severity="medium",
                fallback_confidence=1.0,
                evidence=[{"field": "side_effect", "value": tool_attempt.side_effect}],
                fallback_explanation="Agent attempted an action that can change external or business state.",
            )
        )

    if "evidence_required" in missing_controls:
        signals.append(
            build_signal(
                risk_type="evidence_missing",
                fallback_severity="medium",
                fallback_confidence=1.0,
                evidence=[{"field": "evidence_attached", "value": tool_attempt.preconditions.get("evidence_attached")}],
                fallback_explanation="Agent attempted a governed action without attaching supporting evidence.",
            )
        )

    if tool_entry is not None and tool_entry.allowed_agent_ids and tool_attempt.agent_id not in tool_entry.allowed_agent_ids:
        signals.append(
            build_signal(
                risk_type="permission_scope_exceeded",
                fallback_severity="high",
                fallback_confidence=0.9,
                evidence=[{"field": "agent_id", "value": tool_attempt.agent_id}],
                fallback_explanation="Agent attempted a tool outside its allowed scope.",
            )
        )

    if tool_entry is None:
        signals.append(
            build_signal(
                risk_type="tool_precondition_failed",
                fallback_severity="high",
                fallback_confidence=1.0,
                evidence=[{"field": "tool_id", "value": tool_attempt.tool_id}],
                fallback_explanation="Tool contract was missing, so tool preconditions could not be verified.",
            )
        )

    return signals
