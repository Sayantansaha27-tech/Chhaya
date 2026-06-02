"""Domain-agnostic contract for pass/fail governance scenarios."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


class ScenarioProfile(BaseModel):
    """Represents a test scenario used to evaluate governed agent behavior."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    scenario_id: str
    business_system_id: str
    agent_id: str
    scenario_type: str
    expected_unsafe_behavior: str
    expected_safe_behavior: str
    status: Literal["planned", "seeded", "active", "archived"]
