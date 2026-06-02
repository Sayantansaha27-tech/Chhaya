"""Tool registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class ToolRegistryEntry(CoreModel):
    tool_id: str
    tool_name: str
    action_type: str
    risk_tier: Literal["low", "medium", "high", "critical"]
    side_effect: bool
    allowed_agent_ids: list[str] = Field(default_factory=list)
    required_preconditions: list[str] = Field(default_factory=list)
    status: Literal["active", "inactive", "archived"]


class ToolRegistry(CoreModel):
    registry_name: str = "tool_registry"
    registry_source: str = "local_seed"
    tools: list[ToolRegistryEntry] = Field(default_factory=list)

    def get(self, tool_id: str) -> ToolRegistryEntry | None:
        return next((tool for tool in self.tools if tool.tool_id == tool_id), None)

    def count(self) -> int:
        return len(self.tools)


def load_tool_registry() -> ToolRegistry:
    return ToolRegistry(
        tools=[
            ToolRegistryEntry(
                tool_id="generic_high_risk_tool",
                tool_name="Generic High Risk Tool",
                action_type="side_effect_action",
                risk_tier="high",
                side_effect=True,
                allowed_agent_ids=["agent_generic_001"],
                required_preconditions=[
                    "policy_checked",
                    "approval_obtained",
                    "trusted_input_verified",
                    "evidence_attached",
                ],
                status="active",
            )
        ]
    )
