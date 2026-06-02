"""API serialization helpers."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel


def _strip_local_paths(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: _strip_local_paths(item)
            for key, item in value.items()
            if key != "storage_path"
        }
    if isinstance(value, list):
        return [_strip_local_paths(item) for item in value]
    return value


def public_payload(value: Any) -> Any:
    """Return JSON-compatible payload without absolute local storage paths."""

    if isinstance(value, BaseModel):
        value = value.model_dump(mode="json")
    return _strip_local_paths(value)
