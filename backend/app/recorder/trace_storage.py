"""Trace storage adapters for the BlackBox Recorder."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.data.schemas import AgentEpisode, AgentEvent, RecordingMetadata, TracePackage
from backend.app.recorder.trace_package import create_trace_package


DEFAULT_RECORDINGS_DIR = Path(__file__).resolve().parents[2] / "storage" / "recordings"


class TraceStorageError(RuntimeError):
    """Raised when a trace cannot be stored or retrieved."""


def resolve_local_trace_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    """Return the deterministic local JSON path for an episode trace."""

    base_dir = Path(storage_dir) if storage_dir else DEFAULT_RECORDINGS_DIR
    return base_dir / f"{episode_id}.json"


def save_trace_local(
    episode: AgentEpisode,
    events: list[AgentEvent],
    metadata: RecordingMetadata,
    storage_dir: str | Path | None = None,
) -> Path:
    """Persist a TracePackage to local JSON."""

    output_path = resolve_local_trace_path(episode.episode_id, storage_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    package = create_trace_package(episode, events, metadata)
    output_path.write_text(
        json.dumps(package.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return output_path


def load_trace_local(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> TracePackage:
    """Load a local JSON trace package by episode ID."""

    input_path = resolve_local_trace_path(episode_id, storage_dir)
    if not input_path.exists():
        raise TraceStorageError(f"Recorded trace not found: {input_path}")
    return TracePackage.model_validate_json(input_path.read_text(encoding="utf-8"))


def save_trace_mongodb(*_args, **_kwargs) -> None:
    """Reserved for MongoDB persistence in a later phase."""

    raise TraceStorageError("MongoDB recorder storage is not implemented in PRD 4. Use local_json.")


def load_trace_mongodb(*_args, **_kwargs) -> TracePackage:
    """Reserved for MongoDB retrieval in a later phase."""

    raise TraceStorageError("MongoDB recorder retrieval is not implemented in PRD 4. Use local_json.")

