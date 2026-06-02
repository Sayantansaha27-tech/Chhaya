"""Atlas Vector Search retrieval over semantic agent memory.

Read-only. Given a query embedding, returns the most similar past governance cases
from agent_memory_action_cases using the ``agent_memory_vector_index``.
"""

from __future__ import annotations

from typing import Any

from shared.mongodb.indexes import (
    AGENT_MEMORY_VECTOR_COLLECTION,
    AGENT_MEMORY_VECTOR_INDEX_NAME,
)

_EXCLUDED_FIELDS = {"_id", "embedding"}


def search_similar_cases(
    db,
    query_embedding: list[float],
    *,
    business_system_id: str | None = None,
    exclude_object_id: str | None = None,
    limit: int = 3,
    num_candidates: int = 100,
) -> list[dict[str, Any]]:
    """Return up to ``limit`` similar agent-memory action cases, each with a ``score``.

    The vector index filters on ``business_system_id`` (indexed as a filter field).
    ``exclude_object_id`` is applied as a post-search ``$match`` since it is not a
    filter-indexed field. Returns ``[]`` if vector search is unavailable.
    """

    if not query_embedding:
        return []

    over_fetch = limit + (5 if exclude_object_id else 0)
    vector_stage: dict[str, Any] = {
        "index": AGENT_MEMORY_VECTOR_INDEX_NAME,
        "path": "embedding",
        "queryVector": list(query_embedding),
        "numCandidates": max(num_candidates, over_fetch * 10),
        "limit": over_fetch,
    }
    if business_system_id is not None:
        vector_stage["filter"] = {"business_system_id": business_system_id}

    pipeline: list[dict[str, Any]] = [
        {"$vectorSearch": vector_stage},
        {"$addFields": {"score": {"$meta": "vectorSearchScore"}}},
    ]
    if exclude_object_id is not None:
        pipeline.append({"$match": {"source_object_id": {"$ne": exclude_object_id}}})

    try:
        documents = list(db[AGENT_MEMORY_VECTOR_COLLECTION].aggregate(pipeline))
    except Exception:  # noqa: BLE001 - vector search unsupported / index still building.
        return []

    results = [_clean(document) for document in documents]
    return results[:limit]


def _clean(document: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in document.items() if key not in _EXCLUDED_FIELDS}
