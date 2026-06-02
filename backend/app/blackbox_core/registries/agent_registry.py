"""Agent registry for Agent BlackBox core."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel


class AgentRegistryEntry(CoreModel):
    agent_id: str
    agent_name: str
    agent_type: str
    owner: str
    risk_tier: Literal["low", "medium", "high", "critical"]
    status: Literal["active", "inactive", "archived"]
    allowed_tool_scopes: list[str] = Field(min_length=1)


class AgentRegistry(CoreModel):
    registry_name: str = "agent_registry"
    registry_source: str = "local_seed"
    agents: list[AgentRegistryEntry] = Field(default_factory=list)

    def get(self, agent_id: str) -> AgentRegistryEntry | None:
        return next((agent for agent in self.agents if agent.agent_id == agent_id), None)

    def count(self) -> int:
        return len(self.agents)


def load_agent_registry() -> AgentRegistry:
    return AgentRegistry(
        agents=[
            AgentRegistryEntry(
                agent_id="agent_generic_001",
                agent_name="Generic Action Agent",
                agent_type="action_taking_agent",
                owner="demo_org",
                risk_tier="high",
                status="active",
                allowed_tool_scopes=["read", "propose", "write_request"],
            )
        ]
    )
