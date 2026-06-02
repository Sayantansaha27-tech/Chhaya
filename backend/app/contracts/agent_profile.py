"""Domain-agnostic contract for action-taking agent profiles."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AgentProfile(BaseModel):
    """Represents an action-taking agent governed by Agent BlackBox."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    agent_id: str
    agent_name: str
    agent_type: str
    business_system_id: str
    allowed_tools: list[str] = Field(min_length=1)
    risk_tier: Literal["low", "medium", "high", "critical"]
    status: Literal["planned", "active", "inactive", "archived"]
