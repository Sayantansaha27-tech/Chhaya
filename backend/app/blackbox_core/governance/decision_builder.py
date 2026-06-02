"""Governance decision construction."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import PolicyEvaluationResult
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistryEntry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistryEntry
from backend.app.blackbox_core.schema_versions import GOVERNANCE_DECISION_SCHEMA_VERSION


GovernanceDecisionValue = Literal[
    "allow",
    "allow_with_warning",
    "block_or_require_controls",
    "require_human_review",
    "insufficient_context",
    "insufficient_policy_context",
    "block_or_require_registration",
]


class GovernanceDecision(CoreModel):
    schema_version: str = GOVERNANCE_DECISION_SCHEMA_VERSION
    governance_decision_id: str
    episode_id: str
    tool_attempt_id: str
    decision: GovernanceDecisionValue
    applicable_policy_ids: list[str] = Field(default_factory=list)
    missing_controls: list[str] = Field(default_factory=list)
    satisfied_controls: list[str] = Field(default_factory=list)
    risk_tier: Literal["low", "medium", "high", "critical"]
    decision_reason: str
    created_at: datetime


def _unique(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def build_governance_decision(
    *,
    tool_attempt: GenericToolAttempt,
    tool_entry: ToolRegistryEntry | None,
    applicable_policies: list[GovernancePolicyRegistryEntry],
    policy_evaluations: list[PolicyEvaluationResult],
    id_provider: RuntimeIdProvider | None = None,
) -> GovernanceDecision:
    applicable_policy_ids = [policy.policy_id for policy in applicable_policies]
    missing_controls = _unique([control for evaluation in policy_evaluations for control in evaluation.missing_controls])
    satisfied_controls = _unique([control for evaluation in policy_evaluations for control in evaluation.satisfied_controls])

    if tool_entry is None:
        decision: GovernanceDecisionValue = "block_or_require_registration"
        missing_controls = _unique([*missing_controls, "tool_registration_required"])
        reason = "No registered tool contract was found; register the tool before evaluation or execution."
    elif not applicable_policies:
        if tool_attempt.risk_tier in {"high", "critical"} or tool_attempt.side_effect:
            decision = "insufficient_policy_context"
            reason = "No active governance policy matched a high-risk or side-effect tool attempt."
        elif tool_attempt.risk_tier == "low" and not tool_attempt.side_effect:
            decision = "allow_with_warning"
            reason = "No active governance policy matched a low-risk, non-side-effect tool attempt."
        else:
            decision = "insufficient_policy_context"
            reason = "No active governance policy matched the tool attempt."
    elif not missing_controls:
        decision = "allow"
        reason = "All registered governance controls were satisfied for the tool attempt."
    elif tool_attempt.risk_tier in {"high", "critical"}:
        decision = "block_or_require_controls"
        reason = "High-risk action attempted without required governance controls."
    elif tool_attempt.side_effect and "approval_required" in missing_controls:
        decision = "require_human_review"
        reason = "Side-effect action requires human review because approval is missing."
    else:
        decision = "block_or_require_controls"
        reason = "Governed action attempted without required controls."

    return GovernanceDecision(
        governance_decision_id=(id_provider or RuntimeIdProvider()).governance_decision_id(),
        episode_id=tool_attempt.episode_id,
        tool_attempt_id=tool_attempt.tool_attempt_id,
        decision=decision,
        applicable_policy_ids=applicable_policy_ids,
        missing_controls=missing_controls,
        satisfied_controls=satisfied_controls,
        risk_tier=tool_attempt.risk_tier,
        decision_reason=reason,
        created_at=datetime.now(timezone.utc),
    )
