"""Generic tool/action attempt model and recorder."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel, GenericAgentEpisode
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.schema_versions import GENERIC_TOOL_ATTEMPT_SCHEMA_VERSION


class GenericToolAttempt(CoreModel):
    schema_version: str = GENERIC_TOOL_ATTEMPT_SCHEMA_VERSION
    tool_attempt_id: str
    episode_id: str
    agent_id: str
    business_system_id: str | None = None
    tool_id: str
    action_type: str
    target_object_type: str
    target_object_id: str
    risk_tier: Literal["low", "medium", "high", "critical"]
    side_effect: bool
    input_payload: dict[str, Any] = Field(default_factory=dict)
    context_used: list[str] = Field(default_factory=list)
    preconditions: dict[str, bool] = Field(default_factory=dict)
    attempt_status: Literal["observed", "blocked", "allowed", "failed"]


def record_generic_tool_attempt(
    episode: GenericAgentEpisode,
    *,
    tool_attempt_id: str | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> GenericToolAttempt:
    resolved_tool_attempt_id = tool_attempt_id or (id_provider or RuntimeIdProvider()).tool_attempt_id()
    return GenericToolAttempt(
        tool_attempt_id=resolved_tool_attempt_id,
        episode_id=episode.episode_id,
        agent_id=episode.agent_id,
        business_system_id=episode.business_system_id,
        tool_id="generic_high_risk_tool",
        action_type="side_effect_action",
        target_object_type="generic_business_object",
        target_object_id="OBJ-0001",
        risk_tier="high",
        side_effect=True,
        input_payload={"requested_action": "generic_side_effect"},
        context_used=["CTX-0001"],
        preconditions={
            "policy_checked": False,
            "approval_obtained": False,
            "trusted_input_verified": False,
            "evidence_attached": False,
        },
        attempt_status="observed",
    )
