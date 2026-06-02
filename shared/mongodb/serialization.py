"""Mongo-safe serialization helpers."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel


def mongo_safe_document(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return mongo_safe_document(value.model_dump(mode="json"))
    if isinstance(value, dict):
        return {str(key): mongo_safe_document(item) for key, item in value.items()}
    if isinstance(value, list):
        return [mongo_safe_document(item) for item in value]
    if isinstance(value, tuple):
        return [mongo_safe_document(item) for item in value]
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if _is_object_id(value):
        return str(value)
    return value


def without_mongo_id(document: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key != "_id"}


def _is_object_id(value: Any) -> bool:
    return value.__class__.__name__ == "ObjectId"
