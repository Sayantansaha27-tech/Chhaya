"""Agent BlackBox generic core runtime."""

from __future__ import annotations

from pathlib import Path

from backend.app.blackbox_core.action_attempt import record_generic_tool_attempt
from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage, build_core_governance_package
from backend.app.blackbox_core.context_capture import capture_context_snapshot
from backend.app.blackbox_core.episode import AgentRuntimeProfile, create_agent_episode
from backend.app.blackbox_core.event_recorder import build_core_smoke_events
from backend.app.blackbox_core.failure_engine import generate_failure_findings
from backend.app.blackbox_core.governance.control_resolver import resolve_safety_controls
from backend.app.blackbox_core.governance.policy_engine import evaluate_tool_attempt_with_registries
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.policy_evaluator import GenericGovernancePolicy
from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.blackbox_core.replay_request import build_replay_verification_request
from backend.app.blackbox_core.risk_engine import generate_risk_signals
from backend.app.blackbox_core.storage import save_core_governance_package


def run_core_governance_smoke(
    *,
    save: bool = True,
    storage_dir: str | Path | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> CoreGovernancePackage:
    provider = id_provider or RuntimeIdProvider()
    registries = load_default_registries()
    agent_entry = registries.agent_registry.get("agent_generic_001")
    if agent_entry is None:
        raise RuntimeError("Default agent registry entry missing: agent_generic_001")

    profile = AgentRuntimeProfile.model_validate(agent_entry.model_dump())
    episode = create_agent_episode(profile, id_provider=provider)
    events = build_core_smoke_events(episode, id_provider=provider)
    tool_attempt = record_generic_tool_attempt(episode, id_provider=provider)
    context_snapshot = capture_context_snapshot(episode, id_provider=provider)
    governance_decision, policy_evaluations, applicable_policies, tool_entry = evaluate_tool_attempt_with_registries(
        tool_attempt=tool_attempt,
        tool_registry=registries.tool_registry,
        policy_registry=registries.policy_registry,
        id_provider=provider,
    )
    policies = [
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
    risk_signals = generate_risk_signals(
        tool_attempt=tool_attempt,
        context_snapshot=context_snapshot,
        governance_decision=governance_decision,
        risk_taxonomy_registry=registries.risk_taxonomy_registry,
        tool_entry=tool_entry,
        id_provider=provider,
    )
    failure_findings = generate_failure_findings(
        risk_signals,
        failure_taxonomy_registry=registries.failure_taxonomy_registry,
        governance_decision=governance_decision,
        id_provider=provider,
    )
    safety_controls = resolve_safety_controls(
        governance_decision=governance_decision,
        control_registry=registries.control_registry,
        id_provider=provider,
    )
    replay_request = build_replay_verification_request(episode.episode_id, safety_controls, id_provider=provider)
    package = build_core_governance_package(
        id_provider=provider,
        episode=episode,
        events=events,
        tool_attempts=[tool_attempt],
        context_snapshots=[context_snapshot],
        policies=policies,
        applicable_policies=applicable_policies,
        policies_evaluated=policy_evaluations,
        governance_decision=governance_decision,
        registries_used=registries.registry_sources,
        risk_taxonomy_refs=[signal.risk_type for signal in risk_signals],
        control_registry_refs=[control.control_type for control in safety_controls],
        failure_taxonomy_refs=[finding.failure_type for finding in failure_findings],
        risk_signals=risk_signals,
        failure_findings=failure_findings,
        safety_controls=safety_controls,
        replay_verification_request=replay_request,
    )
    if save:
        save_core_governance_package(package, storage_dir=storage_dir)
    return package
