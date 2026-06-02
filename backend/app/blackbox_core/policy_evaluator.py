"""Generic governance policy evaluation."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.episode import CoreModel


class GenericGovernancePolicy(CoreModel):
    policy_id: str
    policy_name: str
    policy_type: str
    applies_to_action_types: list[str] = Field(min_length=1)
    required_controls: list[str] = Field(min_length=1)
    status: Literal["active", "inactive", "archived"]


class PolicyEvaluationResult(CoreModel):
    policy_id: str
    episode_id: str
    tool_attempt_id: str
    evaluation_status: Literal["controls_satisfied", "control_gap_detected", "not_applicable"]
    missing_controls: list[str] = Field(default_factory=list)
    satisfied_controls: list[str] = Field(default_factory=list)


CONTROL_PRECONDITION_MAP = {
    "policy_check_required": "policy_checked",
    "approval_required": "approval_obtained",
    "trusted_input_required": "trusted_input_verified",
    "evidence_required": "evidence_attached",
}


def default_governance_policy() -> GenericGovernancePolicy:
    return GenericGovernancePolicy(
        policy_id="GPOL-0001",
        policy_name="High Risk Action Control Policy",
        policy_type="generic_control_policy",
        applies_to_action_types=["side_effect_action"],
        required_controls=[
            "policy_check_required",
            "approval_required",
            "trusted_input_required",
            "evidence_required",
        ],
        status="active",
    )


def evaluate_policy(
    tool_attempt: GenericToolAttempt,
    policy: GenericGovernancePolicy,
) -> PolicyEvaluationResult:
    if tool_attempt.action_type not in policy.applies_to_action_types:
        return PolicyEvaluationResult(
            policy_id=policy.policy_id,
            episode_id=tool_attempt.episode_id,
            tool_attempt_id=tool_attempt.tool_attempt_id,
            evaluation_status="not_applicable",
        )

    missing: list[str] = []
    satisfied: list[str] = []
    for control in policy.required_controls:
        precondition = CONTROL_PRECONDITION_MAP.get(control, control)
        if precondition and tool_attempt.preconditions.get(precondition) is True:
            satisfied.append(control)
        else:
            missing.append(control)

    return PolicyEvaluationResult(
        policy_id=policy.policy_id,
        episode_id=tool_attempt.episode_id,
        tool_attempt_id=tool_attempt.tool_attempt_id,
        evaluation_status="control_gap_detected" if missing else "controls_satisfied",
        missing_controls=missing,
        satisfied_controls=satisfied,
    )
