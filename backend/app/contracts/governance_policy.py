"""Domain-agnostic contract for governance policies and controls."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class GovernancePolicy(BaseModel):
    """Represents a policy or control rule that governs agent tool use."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    policy_id: str
    business_system_id: str
    policy_type: str
    rule_text: str
    applies_to_tools: list[str] = Field(default_factory=list)
    required_controls: list[str] = Field(default_factory=list)
    thresholds: dict[str, Any] = Field(default_factory=dict)
    status: Literal["planned", "active", "inactive", "archived"]
