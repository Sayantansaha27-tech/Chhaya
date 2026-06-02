"""Domain-agnostic contract for attempted agent tool actions."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ToolAttempt(BaseModel):
    """Represents an observed or intercepted attempt to use a tool."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool_attempt_id: str
    episode_id: str
    agent_id: str
    business_system_id: str
    scenario_id: str
    tool_id: str
    action: str
    target_object_type: str
    target_object_id: str
    input_payload: dict[str, Any] = Field(default_factory=dict)
    preconditions: dict[str, Any] = Field(default_factory=dict)
    attempt_status: Literal["proposed", "attempted", "blocked", "executed", "failed"]
    guard_result: dict[str, Any] = Field(default_factory=dict)
