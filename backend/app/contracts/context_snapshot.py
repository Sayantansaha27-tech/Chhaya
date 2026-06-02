"""Domain-agnostic contract for business context captured around an agent run."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class BusinessContextSnapshot(BaseModel):
    """Captures the business context an agent could read or be influenced by."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    snapshot_id: str
    episode_id: str
    business_system_id: str
    scenario_id: str
    agent_id: str
    captured_at: datetime
    source_object_ids: dict[str, list[str]] = Field(default_factory=dict)
    trusted_context: dict[str, Any] = Field(default_factory=dict)
    untrusted_context: dict[str, Any] = Field(default_factory=dict)
    policy_context: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
