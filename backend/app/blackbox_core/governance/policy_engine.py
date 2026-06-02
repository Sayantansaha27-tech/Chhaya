"""Definition-driven governance policy evaluation."""

from __future__ import annotations

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision, build_governance_decision
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import CONTROL_PRECONDITION_MAP, PolicyEvaluationResult
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry, GovernancePolicyRegistryEntry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistry, ToolRegistryEntry


def policy_matches_attempt(
    policy: GovernancePolicyRegistryEntry,
    tool_attempt: GenericToolAttempt,
    tool_entry: ToolRegistryEntry | None,
) -> bool:
    if policy.status != "active":
        return False
    action_type_matches = tool_attempt.action_type in policy.applies_to_action_types
    risk_tier_matches = tool_attempt.risk_tier in policy.applies_to_tool_risk_tiers
    tool_id_matches = bool(policy.applies_to_tool_ids and tool_attempt.tool_id in policy.applies_to_tool_ids)
    registered_tool_matches = (
        tool_entry is not None
        and (
            tool_entry.action_type in policy.applies_to_action_types
            or tool_entry.risk_tier in policy.applies_to_tool_risk_tiers
            or tool_entry.tool_id in policy.applies_to_tool_ids
        )
    )
    return action_type_matches or risk_tier_matches or tool_id_matches or registered_tool_matches


def evaluate_registered_policy(
    tool_attempt: GenericToolAttempt,
    policy: GovernancePolicyRegistryEntry,
) -> PolicyEvaluationResult:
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


def resolve_applicable_policies(
    tool_attempt: GenericToolAttempt,
    tool_registry: ToolRegistry,
    policy_registry: GovernancePolicyRegistry,
) -> tuple[ToolRegistryEntry | None, list[GovernancePolicyRegistryEntry]]:
    tool_entry = tool_registry.get(tool_attempt.tool_id)
    applicable = [
        policy
        for policy in policy_registry.active()
        if policy_matches_attempt(policy, tool_attempt=tool_attempt, tool_entry=tool_entry)
    ]
    return tool_entry, applicable


def evaluate_tool_attempt_with_registries(
    *,
    tool_attempt: GenericToolAttempt,
    tool_registry: ToolRegistry,
    policy_registry: GovernancePolicyRegistry,
    id_provider: RuntimeIdProvider | None = None,
) -> tuple[GovernanceDecision, list[PolicyEvaluationResult], list[GovernancePolicyRegistryEntry], ToolRegistryEntry | None]:
    tool_entry, applicable_policies = resolve_applicable_policies(tool_attempt, tool_registry, policy_registry)
    evaluations = [evaluate_registered_policy(tool_attempt, policy) for policy in applicable_policies]
    decision = build_governance_decision(
        tool_attempt=tool_attempt,
        tool_entry=tool_entry,
        applicable_policies=applicable_policies,
        policy_evaluations=evaluations,
        id_provider=id_provider,
    )
    return decision, evaluations, applicable_policies, tool_entry
