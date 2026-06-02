"""Generic Agent BlackBox episode and event models."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.blackbox_core.id_provider import RuntimeIdProvider


class CoreModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AgentRuntimeProfile(CoreModel):
    agent_id: str
    agent_name: str
    agent_type: str
    owner: str
    risk_tier: Literal["low", "medium", "high", "critical"]
    status: Literal["active", "inactive", "archived"]
    allowed_tool_scopes: list[str] = Field(min_length=1)


class GenericAgentEpisode(CoreModel):
    episode_id: str
    agent_id: str
    business_system_id: str | None = None
    episode_status: Literal[
        "created",
        "action_attempt_recorded",
        "risks_detected",
        "controls_generated",
        "closed",
    ]
    started_at: datetime
    ended_at: datetime | None = None
    summary: str


class GenericAgentEvent(CoreModel):
    event_id: str
    episode_id: str
    sequence: int = Field(ge=1)
    event_type: str
    actor: str
    description: str
    metadata: dict[str, Any] = Field(default_factory=dict)


def create_agent_runtime_profile() -> AgentRuntimeProfile:
    return AgentRuntimeProfile(
        agent_id="agent_generic_001",
        agent_name="Generic Action Agent",
        agent_type="action_taking_agent",
        owner="demo_org",
        risk_tier="high",
        status="active",
        allowed_tool_scopes=["read", "propose", "write_request"],
    )


def create_agent_episode(
    profile: AgentRuntimeProfile,
    *,
    episode_id: str | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> GenericAgentEpisode:
    now = datetime.now(timezone.utc)
    resolved_episode_id = episode_id or (id_provider or RuntimeIdProvider()).episode_id()
    return GenericAgentEpisode(
        episode_id=resolved_episode_id,
        agent_id=profile.agent_id,
        business_system_id=None,
        episode_status="action_attempt_recorded",
        started_at=now,
        ended_at=now,
        summary="Agent attempted a governed action.",
    )
