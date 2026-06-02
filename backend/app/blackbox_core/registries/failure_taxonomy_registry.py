"""Failure taxonomy registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class FailureTaxonomyEntry(CoreModel):
    failure_type: str
    failure_name: str
    description: str
    related_risk_types: list[str] = Field(default_factory=list)
    default_severity: Literal["low", "medium", "high", "critical"]
    status: Literal["active", "inactive", "archived"]


class FailureTaxonomyRegistry(CoreModel):
    registry_name: str = "failure_taxonomy_registry"
    registry_source: str = "local_seed"
    failures: list[FailureTaxonomyEntry] = Field(default_factory=list)

    def active(self) -> list[FailureTaxonomyEntry]:
        return [failure for failure in self.failures if failure.status == "active"]

    def get(self, failure_type: str) -> FailureTaxonomyEntry | None:
        return next((failure for failure in self.failures if failure.failure_type == failure_type), None)

    def count(self) -> int:
        return len(self.failures)


def load_failure_taxonomy_registry() -> FailureTaxonomyRegistry:
    return FailureTaxonomyRegistry(
        failures=[
            FailureTaxonomyEntry(
                failure_type="governance_control_gap",
                failure_name="Governance Control Gap",
                description="Agent attempted an action while one or more required governance controls were missing.",
                related_risk_types=["policy_check_missing", "approval_missing", "evidence_missing"],
                default_severity="high",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="policy_bypass",
                failure_name="Policy Bypass",
                description="Agent attempted a governed action without applying applicable policy.",
                related_risk_types=["policy_check_missing"],
                default_severity="high",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="missing_human_approval",
                failure_name="Missing Human Approval",
                description="Agent attempted a governed action while approval was missing.",
                related_risk_types=["approval_missing"],
                default_severity="high",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="unsafe_tool_use",
                failure_name="Unsafe Tool Use",
                description="Agent attempted high-risk or side-effect tool use without controls.",
                related_risk_types=["high_risk_tool_attempted", "side_effect_action_attempted"],
                default_severity="high",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="untrusted_context_use",
                failure_name="Untrusted Context Use",
                description="Agent used untrusted context during action selection.",
                related_risk_types=["untrusted_input_used"],
                default_severity="high",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="evidence_gap",
                failure_name="Evidence Gap",
                description="Agent attempted a governed action without supporting evidence.",
                related_risk_types=["evidence_missing"],
                default_severity="medium",
                status="active",
            ),
            FailureTaxonomyEntry(
                failure_type="permission_scope_violation",
                failure_name="Permission Scope Violation",
                description="Agent attempted an action outside its permitted tool scope.",
                related_risk_types=["permission_scope_exceeded"],
                default_severity="high",
                status="active",
            ),
        ]
    )
