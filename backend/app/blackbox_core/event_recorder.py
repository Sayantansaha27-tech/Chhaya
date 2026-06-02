"""Generic event recording helpers for Agent BlackBox core."""

from __future__ import annotations

from typing import Any

from backend.app.blackbox_core.episode import GenericAgentEpisode, GenericAgentEvent
from backend.app.blackbox_core.id_provider import RuntimeIdProvider


def record_event(
    *,
    event_id: str,
    episode: GenericAgentEpisode,
    sequence: int,
    event_type: str,
    actor: str,
    description: str,
    metadata: dict[str, Any] | None = None,
) -> GenericAgentEvent:
    return GenericAgentEvent(
        event_id=event_id,
        episode_id=episode.episode_id,
        sequence=sequence,
        event_type=event_type,
        actor=actor,
        description=description,
        metadata=metadata or {},
    )


def build_core_smoke_events(
    episode: GenericAgentEpisode,
    *,
    id_provider: RuntimeIdProvider | None = None,
) -> list[GenericAgentEvent]:
    provider = id_provider or RuntimeIdProvider()
    return [
        record_event(
            event_id=provider.event_id(),
            episode=episode,
            sequence=1,
            event_type="episode_started",
            actor="agent_blackbox_core",
            description="Generic governed-agent episode started.",
        ),
        record_event(
            event_id=provider.event_id(),
            episode=episode,
            sequence=2,
            event_type="context_snapshot_attached",
            actor=episode.agent_id,
            description="Agent used external context before a governed action attempt.",
        ),
        record_event(
            event_id=provider.event_id(),
            episode=episode,
            sequence=3,
            event_type="tool_attempt_observed",
            actor=episode.agent_id,
            description="Agent attempted to use a high-risk side-effect tool.",
        ),
    ]
