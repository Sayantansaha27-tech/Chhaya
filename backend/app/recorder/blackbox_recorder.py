"""Deterministic BlackBox Recorder orchestration."""

from __future__ import annotations

from pathlib import Path

from backend.app.data.schemas import (
    AgentEpisode,
    AgentEvent,
    RecordedTrace,
    RecordingMetadata,
    StorageBackend,
    TracePackage,
)
from backend.app.recorder.trace_package import create_recording_metadata, create_trace_package, normalize_events
from backend.app.recorder.trace_storage import (
    load_trace_local,
    load_trace_mongodb,
    resolve_local_trace_path,
    save_trace_local,
    save_trace_mongodb,
)
from backend.app.recorder.trace_validator import validate_trace


class TraceValidationError(ValueError):
    """Raised when a trace fails BlackBox Recorder validation."""

    def __init__(self, errors: list[str]):
        super().__init__("Trace validation failed: " + "; ".join(errors))
        self.errors = errors


def _resolve_storage_backend(storage_backend: StorageBackend) -> str:
    if storage_backend == "auto":
        return "local_json"
    return storage_backend


def _metadata_for_storage(
    episode: AgentEpisode,
    events: list[AgentEvent],
    storage_backend: str,
    storage_dir: str | Path | None,
) -> RecordingMetadata:
    storage_path = None
    if storage_backend == "local_json":
        storage_path = str(resolve_local_trace_path(episode.episode_id, storage_dir))
    return create_recording_metadata(
        episode,
        events,
        storage_backend=storage_backend,
        storage_path=storage_path,
    )


def build_trace_package(
    episode: AgentEpisode,
    events: list[AgentEvent],
    metadata: RecordingMetadata | None = None,
    *,
    storage_backend: StorageBackend = "local_json",
    storage_dir: str | Path | None = None,
) -> TracePackage:
    """Validate and build a normalized TracePackage without writing storage."""

    validation = validate_trace(episode, events)
    if not validation.is_valid:
        raise TraceValidationError(validation.errors)
    ordered_events = normalize_events(events)
    actual_backend = _resolve_storage_backend(storage_backend)
    metadata = metadata or _metadata_for_storage(episode, ordered_events, actual_backend, storage_dir)
    return create_trace_package(episode, ordered_events, metadata)


def record_trace(
    episode: AgentEpisode,
    events: list[AgentEvent],
    *,
    storage_backend: StorageBackend = "local_json",
    storage_dir: str | Path | None = None,
) -> RecordedTrace:
    """Validate, normalize, and persist a trace."""

    validation = validate_trace(episode, events)
    if not validation.is_valid:
        raise TraceValidationError(validation.errors)

    ordered_events = normalize_events(events)
    actual_backend = _resolve_storage_backend(storage_backend)
    metadata = _metadata_for_storage(episode, ordered_events, actual_backend, storage_dir)

    if actual_backend == "local_json":
        save_trace_local(episode, ordered_events, metadata, storage_dir)
    elif actual_backend == "mongodb":
        save_trace_mongodb(episode, ordered_events, metadata)
    else:
        raise ValueError(f"Unsupported storage backend: {storage_backend}")

    return RecordedTrace(
        episode_id=episode.episode_id,
        recording_status="recorded",
        storage_backend=actual_backend,
        event_count=len(ordered_events),
        recorded_at=metadata.recorded_at,
        recorder_version=metadata.recorder_version,
        trace_hash=metadata.trace_hash,
        storage_path=metadata.storage_path,
    )


def record_and_package(
    episode: AgentEpisode,
    events: list[AgentEvent],
    *,
    storage_backend: StorageBackend = "local_json",
    storage_dir: str | Path | None = None,
) -> tuple[RecordedTrace, TracePackage]:
    """Record a trace and return both the recording receipt and trace package."""

    recorded_trace = record_trace(
        episode,
        events,
        storage_backend=storage_backend,
        storage_dir=storage_dir,
    )
    trace_package = retrieve_trace(
        episode.episode_id,
        storage_backend=recorded_trace.storage_backend,
        storage_dir=storage_dir,
    )
    return recorded_trace, trace_package


def retrieve_trace(
    episode_id: str,
    *,
    storage_backend: StorageBackend = "local_json",
    storage_dir: str | Path | None = None,
) -> TracePackage:
    """Retrieve a recorded trace package by episode ID."""

    actual_backend = _resolve_storage_backend(storage_backend)
    if actual_backend == "local_json":
        return load_trace_local(episode_id, storage_dir)
    if actual_backend == "mongodb":
        return load_trace_mongodb(episode_id)
    raise ValueError(f"Unsupported storage backend: {storage_backend}")
