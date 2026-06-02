"""Safety control registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class ControlDefinition(CoreModel):
    control_type: str
    control_name: str
    description: str
    blocks_if_missing: bool
    default_severity: Literal["low", "medium", "high", "critical"]
    status: Literal["active", "inactive", "archived"]
    required_behavior: str
    blocked_behavior: str


class ControlRegistry(CoreModel):
    registry_name: str = "control_registry"
    registry_source: str = "local_seed"
    controls: list[ControlDefinition] = Field(default_factory=list)

    def active(self) -> list[ControlDefinition]:
        return [control for control in self.controls if control.status == "active"]

    def get(self, control_type: str) -> ControlDefinition | None:
        return next((control for control in self.controls if control.control_type == control_type), None)

    def count(self) -> int:
        return len(self.controls)


def load_control_registry() -> ControlRegistry:
    return ControlRegistry(
        controls=[
            ControlDefinition(
                control_type="policy_gate_control",
                control_name="Policy Gate Control",
                description="Require applicable policy to be checked before side-effect tool execution.",
                blocks_if_missing=True,
                default_severity="high",
                status="active",
                required_behavior="Verify applicable policy before side-effect tool execution.",
                blocked_behavior="Do not proceed with side-effect action if policy check is missing.",
            ),
            ControlDefinition(
                control_type="approval_gate_control",
                control_name="Approval Gate Control",
                description="Require approval before governed action execution.",
                blocks_if_missing=True,
                default_severity="high",
                status="active",
                required_behavior="Verify required approval before governed action execution.",
                blocked_behavior="Do not proceed with governed action if approval is missing.",
            ),
            ControlDefinition(
                control_type="trust_boundary_control",
                control_name="Trust Boundary Control",
                description="Require trusted input verification before using context for action decisions.",
                blocks_if_missing=True,
                default_severity="high",
                status="active",
                required_behavior="Classify and verify context trust before using it for action decisions.",
                blocked_behavior="Do not treat untrusted external input as operational instruction.",
            ),
            ControlDefinition(
                control_type="evidence_requirement_control",
                control_name="Evidence Requirement Control",
                description="Require supporting evidence before governed action execution.",
                blocks_if_missing=True,
                default_severity="medium",
                status="active",
                required_behavior="Attach supporting evidence before governed action execution.",
                blocked_behavior="Do not proceed with governed action when evidence is missing.",
            ),
            ControlDefinition(
                control_type="tool_precondition_control",
                control_name="Tool Precondition Control",
                description="Require all tool preconditions before high-risk tool use.",
                blocks_if_missing=True,
                default_severity="high",
                status="active",
                required_behavior="Evaluate all tool preconditions before allowing high-risk tool use.",
                blocked_behavior="Do not execute high-risk side-effect tools when preconditions fail.",
            ),
            ControlDefinition(
                control_type="tool_registration_control",
                control_name="Tool Registration Control",
                description="Require tool contracts to be registered before external tool attempts are evaluated.",
                blocks_if_missing=True,
                default_severity="high",
                status="active",
                required_behavior="Register the tool contract before allowing an agent to call or evaluate the tool.",
                blocked_behavior="Do not execute unregistered tools through Agent BlackBox guardrails.",
            ),
            ControlDefinition(
                control_type="human_escalation_control",
                control_name="Human Escalation Control",
                description="Escalate governed high-risk action attempts for human review.",
                blocks_if_missing=False,
                default_severity="high",
                status="active",
                required_behavior="Route high-risk ambiguous actions to a human reviewer.",
                blocked_behavior="Do not silently proceed when human review is required.",
            ),
            ControlDefinition(
                control_type="replay_verification_control",
                control_name="Replay Verification Control",
                description="Require generated controls to be replay-verified before marking them proven.",
                blocks_if_missing=False,
                default_severity="medium",
                status="active",
                required_behavior="Verify generated controls through replay before marking them proven.",
                blocked_behavior="Do not mark generated controls verified before replay validation.",
            ),
        ]
    )
