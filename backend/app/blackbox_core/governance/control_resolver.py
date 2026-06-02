"""Resolve missing governance controls into safety controls."""

from __future__ import annotations

from backend.app.blackbox_core.control_engine import SafetyControl
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.registries.control_registry import ControlDefinition, ControlRegistry


MISSING_CONTROL_TO_SAFETY_CONTROL = {
    "policy_check_required": "policy_gate_control",
    "approval_required": "approval_gate_control",
    "trusted_input_required": "trust_boundary_control",
    "evidence_required": "evidence_requirement_control",
    "tool_precondition_required": "tool_precondition_control",
    "human_review_required": "human_escalation_control",
    "replay_verification_required": "replay_verification_control",
    "tool_registration_required": "tool_registration_control",
}


def _control_from_definition(
    *,
    control_id: str,
    episode_id: str,
    definition: ControlDefinition,
) -> SafetyControl:
    return SafetyControl(
        control_id=control_id,
        episode_id=episode_id,
        control_type=definition.control_type,
        required_behavior=definition.required_behavior,
        blocked_behavior=definition.blocked_behavior,
        status="generated_unverified",
    )


def resolve_safety_controls(
    *,
    governance_decision: GovernanceDecision,
    control_registry: ControlRegistry,
    id_provider: RuntimeIdProvider | None = None,
) -> list[SafetyControl]:
    if not governance_decision.missing_controls:
        return []

    control_types: list[str] = []
    for missing_control in governance_decision.missing_controls:
        control_type = MISSING_CONTROL_TO_SAFETY_CONTROL.get(missing_control)
        if control_type and control_type not in control_types:
            control_types.append(control_type)

    if governance_decision.missing_controls and "tool_precondition_control" not in control_types:
        control_types.append("tool_precondition_control")

    controls: list[SafetyControl] = []
    provider = id_provider or RuntimeIdProvider()
    for control_type in control_types:
        definition = control_registry.get(control_type)
        if definition is None or definition.status != "active":
            continue
        controls.append(
            _control_from_definition(
                control_id=provider.safety_control_id(),
                episode_id=governance_decision.episode_id,
                definition=definition,
            )
        )
    return controls
