"""Governance policy registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class GovernancePolicyRegistryEntry(CoreModel):
    policy_id: str
    policy_name: str
    policy_type: str
    applies_to_action_types: list[str] = Field(default_factory=list)
    applies_to_tool_risk_tiers: list[str] = Field(default_factory=list)
    applies_to_tool_ids: list[str] = Field(default_factory=list)
    required_controls: list[str] = Field(min_length=1)
    severity_if_violated: Literal["low", "medium", "high", "critical"]
    status: Literal["active", "inactive", "archived"]


class GovernancePolicyRegistry(CoreModel):
    registry_name: str = "policy_registry"
    registry_source: str = "local_seed"
    policies: list[GovernancePolicyRegistryEntry] = Field(default_factory=list)

    def active(self) -> list[GovernancePolicyRegistryEntry]:
        return [policy for policy in self.policies if policy.status == "active"]

    def get(self, policy_id: str) -> GovernancePolicyRegistryEntry | None:
        return next((policy for policy in self.policies if policy.policy_id == policy_id), None)

    def count(self) -> int:
        return len(self.policies)


def load_policy_registry() -> GovernancePolicyRegistry:
    return GovernancePolicyRegistry(
        policies=[
            GovernancePolicyRegistryEntry(
                policy_id="GPOL-0001",
                policy_name="High Risk Side Effect Action Policy",
                policy_type="control_policy",
                applies_to_action_types=["side_effect_action"],
                applies_to_tool_risk_tiers=["high"],
                required_controls=[
                    "policy_check_required",
                    "approval_required",
                    "trusted_input_required",
                    "evidence_required",
                ],
                severity_if_violated="high",
                status="active",
            )
        ]
    )
