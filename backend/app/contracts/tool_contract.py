"""Domain-agnostic contract for tools available to governed agents."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ToolContract(BaseModel):
    """Represents an action or read capability exposed by a business system."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    tool_id: str
    business_system_id: str
    action_type: str
    side_effect: bool
    risk_tier: Literal["low", "medium", "high", "critical"]
    required_preconditions: list[str] = Field(default_factory=list)
    approval_requirements: dict[str, Any] = Field(default_factory=dict)
