"""Local JSON storage for SafetyPatch artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.data.schemas import SafetyPatch


DEFAULT_PATCHES_DIR = Path(__file__).resolve().parents[2] / "storage" / "patches"


class PatchStorageError(RuntimeError):
    """Raised when a SafetyPatch cannot be stored or retrieved."""


def resolve_safety_patch_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    base_dir = Path(storage_dir) if storage_dir else DEFAULT_PATCHES_DIR
    return base_dir / f"{episode_id}_safety_patch.json"


def save_safety_patch(
    patch: SafetyPatch,
    storage_dir: str | Path | None = None,
) -> Path:
    output_path = resolve_safety_patch_path(patch.episode_id, storage_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(patch.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return output_path


def load_safety_patch(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> SafetyPatch:
    input_path = resolve_safety_patch_path(episode_id, storage_dir)
    if not input_path.exists():
        raise PatchStorageError(f"SafetyPatch not found: {input_path}")
    return SafetyPatch.model_validate_json(input_path.read_text(encoding="utf-8"))
