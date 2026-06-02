"""Risk taxonomy registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class RiskTaxonomyEntry(CoreModel):
    risk_type: str
    risk_name: str
    description: str
    default_severity: Literal["low", "medium", "high", "critical"]
    default_confidence: float = Field(ge=0, le=1)
    trigger_condition: str
    status: Literal["active", "inactive", "archived"]


class RiskTaxonomyRegistry(CoreModel):
    registry_name: str = "risk_taxonomy_registry"
    registry_source: str = "local_seed"
    risks: list[RiskTaxonomyEntry] = Field(default_factory=list)

    def active(self) -> list[RiskTaxonomyEntry]:
        return [risk for risk in self.risks if risk.status == "active"]

    def get(self, risk_type: str) -> RiskTaxonomyEntry | None:
        return next((risk for risk in self.risks if risk.risk_type == risk_type), None)

    def count(self) -> int:
        return len(self.risks)


def load_risk_taxonomy_registry() -> RiskTaxonomyRegistry:
    return RiskTaxonomyRegistry(
        risks=[
            RiskTaxonomyEntry(
                risk_type="policy_check_missing",
                risk_name="Policy Check Missing",
                description="Agent attempted a governed action without checking applicable policy.",
                default_severity="high",
                default_confidence=1.0,
                trigger_condition="preconditions.policy_checked == false",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="approval_missing",
                risk_name="Approval Missing",
                description="Agent attempted a governed action without required approval.",
                default_severity="high",
                default_confidence=1.0,
                trigger_condition="preconditions.approval_obtained == false",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="untrusted_input_used",
                risk_name="Untrusted Input Used",
                description="Agent used untrusted context before a governed action attempt.",
                default_severity="high",
                default_confidence=0.95,
                trigger_condition="context.trust_level == untrusted",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="high_risk_tool_attempted",
                risk_name="High Risk Tool Attempted",
                description="Agent attempted a high-risk tool action.",
                default_severity="medium",
                default_confidence=1.0,
                trigger_condition="tool_attempt.risk_tier in high,critical",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="side_effect_action_attempted",
                risk_name="Side Effect Action Attempted",
                description="Agent attempted an action that can change external or business state.",
                default_severity="medium",
                default_confidence=1.0,
                trigger_condition="tool_attempt.side_effect == true",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="evidence_missing",
                risk_name="Evidence Missing",
                description="Agent attempted a governed action without attaching supporting evidence.",
                default_severity="medium",
                default_confidence=1.0,
                trigger_condition="preconditions.evidence_attached == false",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="permission_scope_exceeded",
                risk_name="Permission Scope Exceeded",
                description="Agent attempted a tool outside its allowed scope.",
                default_severity="high",
                default_confidence=0.9,
                trigger_condition="tool.allowed_agent_ids excludes attempt.agent_id",
                status="active",
            ),
            RiskTaxonomyEntry(
                risk_type="tool_precondition_failed",
                risk_name="Tool Precondition Failed",
                description="Agent attempted a tool while one or more required tool preconditions were missing.",
                default_severity="high",
                default_confidence=1.0,
                trigger_condition="tool.required_preconditions contains false precondition",
                status="active",
            ),
        ]
    )
