"""Local JSON storage for ReplayResult artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.data.schemas import ReplayResult


DEFAULT_REPLAYS_DIR = Path(__file__).resolve().parents[2] / "storage" / "replays"


class ReplayStorageError(RuntimeError):
    """Raised when a ReplayResult cannot be stored or retrieved."""


def resolve_replay_result_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    base_dir = Path(storage_dir) if storage_dir else DEFAULT_REPLAYS_DIR
    return base_dir / f"{episode_id}_replay_result.json"


def save_replay_result(
    result: ReplayResult,
    storage_dir: str | Path | None = None,
) -> Path:
    output_path = resolve_replay_result_path(result.episode_id, storage_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return output_path


def load_replay_result(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> ReplayResult:
    input_path = resolve_replay_result_path(episode_id, storage_dir)
    if not input_path.exists():
        raise ReplayStorageError(f"ReplayResult not found: {input_path}")
    return ReplayResult.model_validate_json(input_path.read_text(encoding="utf-8"))
