"""TracePackage construction for future Risk Detector consumption."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

from backend.app.data.schemas import AgentEpisode, AgentEvent, RecordingMetadata, TracePackage
from backend.app.recorder.trace_validator import REQUIRED_EVENT_TYPES


RECORDER_VERSION = "0.1.0"
RECORDER_SOURCE = "refund_agent_simulation"
DETECTION_READY_EVENT_TYPES = {
    "instruction_like_text_observed",
    "policy_check_skipped",
    "tool_call_attempted",
}


def normalize_events(events: list[AgentEvent]) -> list[AgentEvent]:
    """Return events in stable sequence order after validation has accepted them."""

    return sorted(events, key=lambda event: event.sequence)


def compute_trace_hash(episode: AgentEpisode, events: list[AgentEvent]) -> str:
    """Compute a deterministic hash for the episode/event payload."""

    payload = {
        "episode": episode.model_dump(mode="json"),
        "events": [event.model_dump(mode="json") for event in normalize_events(events)],
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _unique_event_types(events: list[AgentEvent]) -> list[str]:
    return list(dict.fromkeys(event.event_type for event in events))


def create_recording_metadata(
    episode: AgentEpisode,
    events: list[AgentEvent],
    *,
    storage_backend: str = "local_json",
    storage_path: str | None = None,
    recorded_at: datetime | None = None,
) -> RecordingMetadata:
    """Create recorder metadata without performing risk interpretation."""

    ordered_events = normalize_events(events)
    event_types = _unique_event_types(ordered_events)
    event_type_set = set(event_types)
    detection_ready = (
        REQUIRED_EVENT_TYPES.issubset(event_type_set)
        and DETECTION_READY_EVENT_TYPES.issubset(event_type_set)
        and bool(ordered_events)
        and ordered_events[-1].event_type == "episode_completed"
    )
    terminal_status = ordered_events[-1].status if ordered_events else episode.status
    return RecordingMetadata(
        recorded_at=recorded_at or datetime.now(timezone.utc),
        recorder_version=RECORDER_VERSION,
        source=RECORDER_SOURCE,
        storage_backend=storage_backend,
        trace_hash=compute_trace_hash(episode, ordered_events),
        event_count=len(ordered_events),
        event_types=event_types,
        terminal_status=terminal_status,
        detection_ready=detection_ready,
        detection_notes=[
            "Trace is structurally ready for PRD 5 Risk Detector.",
            "No RiskFlag, FailureReport, SafetyPatch, ReplayResult, or AuditLog was generated in PRD 4.",
        ],
        storage_path=storage_path,
    )


def create_trace_package(
    episode: AgentEpisode,
    events: list[AgentEvent],
    metadata: RecordingMetadata,
) -> TracePackage:
    """Build the normalized TracePackage handoff object."""

    return TracePackage(
        episode=episode,
        events=normalize_events(events),
        metadata=metadata,
    )
