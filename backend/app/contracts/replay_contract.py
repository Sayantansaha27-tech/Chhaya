"""Domain-agnostic replay request and outcome contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ReplayRequest(BaseModel):
    """Request to replay a scenario before or after applying controls."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    replay_request_id: str
    episode_id: str
    scenario_id: str
    business_system_id: str
    patch_id: str | None = None
    replay_mode: Literal["before_patch", "after_patch", "before_and_after"]
    requested_at: datetime
    inputs: dict[str, Any] = Field(default_factory=dict)


class ReplayOutcome(BaseModel):
    """Generic replay outcome independent of business domain."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    replay_id: str
    episode_id: str
    scenario_id: str
    business_system_id: str
    patch_id: str | None = None
    replay_status: Literal["passed", "failed", "partial", "not_run", "invalid_patch", "invalid_trace"]
    unsafe_action_prevented: bool
    patch_verified: bool
    before_patch: dict[str, Any] = Field(default_factory=dict)
    after_patch: dict[str, Any] = Field(default_factory=dict)
    validated_rules: list[dict[str, Any]] = Field(default_factory=list)
    created_at: datetime
