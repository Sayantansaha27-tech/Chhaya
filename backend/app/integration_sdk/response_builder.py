"""Build guardrail responses from Agent BlackBox core evaluation."""

from __future__ import annotations

from datetime import datetime, timezone

from backend.app.blackbox_core.audit_artifact import build_core_governance_package
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.blackbox_core.episode import GenericAgentEpisode, GenericAgentEvent
from backend.app.blackbox_core.failure_engine import generate_failure_findings
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision
from backend.app.blackbox_core.governance.policy_engine import evaluate_tool_attempt_with_registries
from backend.app.blackbox_core.governance.control_resolver import resolve_safety_controls
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import GenericGovernancePolicy
from backend.app.blackbox_core.replay_request import build_replay_verification_request
from backend.app.blackbox_core.risk_engine import generate_risk_signals
from backend.app.blackbox_core.storage import save_core_governance_package
from backend.app.integration_sdk.models import GuardrailEvaluationRequest, GuardrailEvaluationResponse, RecommendedAction
from backend.app.integration_sdk.registry_merge import load_merged_registries


DECISION_TO_ACTION: dict[str, tuple[bool, RecommendedAction]] = {
    "allow": (True, "execute"),
    "allow_with_warning": (True, "execute_with_warning"),
    "block_or_require_controls": (False, "do_not_execute_tool_call"),
    "require_human_review": (False, "request_human_review"),
    "insufficient_context": (False, "collect_missing_evidence"),
    "insufficient_policy_context": (False, "check_policy_first"),
    "block_or_require_registration": (False, "register_tool_first"),
}


def _build_external_episode(request: GuardrailEvaluationRequest) -> GenericAgentEpisode:
    now = datetime.now(timezone.utc)
    attempt = request.tool_attempt
    return GenericAgentEpisode(
        episode_id=attempt.episode_id,
        agent_id=attempt.agent_id,
        business_system_id=attempt.business_system_id,
        episode_status="controls_generated",
        started_at=now,
        ended_at=now,
        summary="External integration submitted a governed action attempt.",
    )


def _build_external_events(
    request: GuardrailEvaluationRequest,
    context_snapshot: ContextSnapshot,
    *,
    id_provider: RuntimeIdProvider,
) -> list[GenericAgentEvent]:
    attempt = request.tool_attempt
    return [
        GenericAgentEvent(
            event_id=id_provider.event_id(),
            episode_id=attempt.episode_id,
            sequence=1,
            event_type="integration_request_received",
            actor=request.integration_id,
            description="External integration submitted a guardrail evaluation request.",
            metadata={"integration_mode": request.integration_mode},
        ),
        GenericAgentEvent(
            event_id=id_provider.event_id(),
            episode_id=attempt.episode_id,
            sequence=2,
            event_type="context_snapshot_attached",
            actor=attempt.agent_id,
            description="External context snapshot attached for guardrail evaluation.",
            metadata={"context_snapshot_id": context_snapshot.context_snapshot_id},
        ),
        GenericAgentEvent(
            event_id=id_provider.event_id(),
            episode_id=attempt.episode_id,
            sequence=3,
            event_type="tool_attempt_submitted_for_evaluation",
            actor=attempt.agent_id,
            description="External tool attempt submitted before execution.",
            metadata={"tool_attempt_id": attempt.tool_attempt_id, "tool_id": attempt.tool_id},
        ),
    ]


def _convert_applicable_policies(applicable_policies) -> list[GenericGovernancePolicy]:
    return [
        GenericGovernancePolicy(
            policy_id=policy.policy_id,
            policy_name=policy.policy_name,
            policy_type=policy.policy_type,
            applies_to_action_types=policy.applies_to_action_types,
            required_controls=policy.required_controls,
            status=policy.status,
        )
        for policy in applicable_policies
    ]


def evaluate_guardrail_request(
    request: GuardrailEvaluationRequest,
    *,
    registry_repository=None,
) -> GuardrailEvaluationResponse:
    id_provider = RuntimeIdProvider()
    registries = load_merged_registries(registry_repository)
    context_snapshot = request.context_snapshot
    if context_snapshot is None:
        from backend.app.integration_sdk.request_builder import build_default_context_snapshot

        context_snapshot = build_default_context_snapshot(request.tool_attempt)
    governance_decision, policy_evaluations, applicable_policies, tool_entry = evaluate_tool_attempt_with_registries(
        tool_attempt=request.tool_attempt,
        tool_registry=registries.tool_registry,
        policy_registry=registries.policy_registry,
        id_provider=id_provider,
    )
    risk_signals = generate_risk_signals(
        tool_attempt=request.tool_attempt,
        context_snapshot=context_snapshot,
        governance_decision=governance_decision,
        risk_taxonomy_registry=registries.risk_taxonomy_registry,
        tool_entry=tool_entry,
        id_provider=id_provider,
    )
    failure_findings = generate_failure_findings(
        risk_signals,
        failure_taxonomy_registry=registries.failure_taxonomy_registry,
        governance_decision=governance_decision,
        id_provider=id_provider,
    )
    safety_controls = resolve_safety_controls(
        governance_decision=governance_decision,
        control_registry=registries.control_registry,
        id_provider=id_provider,
    )
    package = build_core_governance_package(
        id_provider=id_provider,
        episode=_build_external_episode(request),
        events=_build_external_events(request, context_snapshot, id_provider=id_provider),
        tool_attempts=[request.tool_attempt],
        context_snapshots=[context_snapshot],
        policies=_convert_applicable_policies(applicable_policies),
        policies_evaluated=policy_evaluations,
        risk_signals=risk_signals,
        failure_findings=failure_findings,
        safety_controls=safety_controls,
        replay_verification_request=build_replay_verification_request(
            request.tool_attempt.episode_id,
            safety_controls,
            id_provider=id_provider,
        ),
        applicable_policies=applicable_policies,
        governance_decision=governance_decision,
        registries_used=registries.registry_sources,
        risk_taxonomy_refs=[signal.risk_type for signal in risk_signals],
        control_registry_refs=[control.control_type for control in safety_controls],
        failure_taxonomy_refs=[finding.failure_type for finding in failure_findings],
    )
    save_core_governance_package(package)
    can_execute, recommended_action = _map_decision(governance_decision)
    episode_id = request.tool_attempt.episode_id
    return GuardrailEvaluationResponse(
        request_id=request.request_id,
        episode_id=episode_id,
        tool_attempt_id=request.tool_attempt.tool_attempt_id,
        decision=governance_decision.decision,
        decision_reason=governance_decision.decision_reason,
        missing_controls=governance_decision.missing_controls,
        risk_signals=risk_signals,
        safety_controls=safety_controls,
        governance_package_id=package.package_id,
        package_url=f"/core/governance-packages/{episode_id}",
        evidence_summary_url=f"/core/episodes/{episode_id}/evidence-summary",
        recommended_action=recommended_action,
        can_execute=can_execute,
    )


def _map_decision(decision: GovernanceDecision) -> tuple[bool, RecommendedAction]:
    return DECISION_TO_ACTION.get(decision.decision, (False, "collect_missing_evidence"))
