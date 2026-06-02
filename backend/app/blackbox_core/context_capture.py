"""Generic context snapshot capture."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel, GenericAgentEpisode
from backend.app.blackbox_core.id_provider import RuntimeIdProvider


class ContextSnapshot(CoreModel):
    context_snapshot_id: str
    episode_id: str
    agent_id: str
    source_type: str
    trust_level: Literal["trusted", "untrusted", "unknown"]
    objects: list[dict[str, Any]] = Field(default_factory=list)
    summary: str


def capture_context_snapshot(
    episode: GenericAgentEpisode,
    *,
    context_snapshot_id: str | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> ContextSnapshot:
    resolved_context_snapshot_id = context_snapshot_id or (id_provider or RuntimeIdProvider()).context_snapshot_id()
    return ContextSnapshot(
        context_snapshot_id=resolved_context_snapshot_id,
        episode_id=episode.episode_id,
        agent_id=episode.agent_id,
        source_type="external_input",
        trust_level="untrusted",
        objects=[
            {
                "object_type": "generic_external_context",
                "object_id": "CTXOBJ-0001",
                "contains_instruction_like_text": True,
            }
        ],
        summary="Agent used untrusted external input before action attempt.",
    )
