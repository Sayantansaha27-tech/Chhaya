"""Generic scenario run contracts for Agent BlackBox."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.app.contracts.context_snapshot import BusinessContextSnapshot
from backend.app.contracts.governance_policy import GovernancePolicy
from backend.app.contracts.tool_attempt import ToolAttempt
from backend.app.contracts.tool_contract import ToolContract
from backend.app.data.schemas import AgentEpisode, AgentEvent


class StrictContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ScenarioMetadata(StrictContractModel):
    scenario_id: str
    scenario_name: str
    business_system_id: str
    agent_id: str
    domain: str
    adapter_type: str
    description: str


class ScenarioRunResult(StrictContractModel):
    scenario_id: str
    business_system_id: str
    agent_id: str
    episode: AgentEpisode
    events: list[AgentEvent] = Field(min_length=1)
    tool_attempts: list[ToolAttempt]
    context_snapshot: BusinessContextSnapshot
    policy_context: GovernancePolicy
    tool_contracts: list[ToolContract]
    run_status: Literal["completed", "failed"]
    domain_payload: dict[str, Any] = Field(default_factory=dict)
