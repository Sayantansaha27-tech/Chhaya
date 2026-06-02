"""Tests for the Atlas $vectorSearch retrieval helper (pipeline + result shaping)."""

from __future__ import annotations

import unittest
from typing import Any

from shared.mongodb.vector_search import search_similar_cases


class _CapturingCollection:
    def __init__(self, documents: list[dict[str, Any]]) -> None:
        self._documents = documents
        self.last_pipeline: list[dict[str, Any]] | None = None

    def aggregate(self, pipeline):
        self.last_pipeline = pipeline
        return list(self._documents)


class _CapturingDb:
    def __init__(self, collection: _CapturingCollection) -> None:
        self._collection = collection

    def __getitem__(self, _name: str) -> _CapturingCollection:
        return self._collection


def _docs() -> list[dict[str, Any]]:
    return [
        {"_id": "x1", "memory_id": "MEM-A", "embedding": [0.1], "decision": "allow", "score": 0.99},
        {"_id": "x2", "memory_id": "MEM-B", "embedding": [0.2], "decision": "block", "score": 0.90},
        {"_id": "x3", "memory_id": "MEM-C", "embedding": [0.3], "decision": "block", "score": 0.80},
    ]


class VectorSearchTest(unittest.TestCase):
    def test_empty_embedding_returns_empty(self) -> None:
        collection = _CapturingCollection(_docs())
        self.assertEqual([], search_similar_cases(_CapturingDb(collection), []))
        self.assertIsNone(collection.last_pipeline)

    def test_strips_internal_fields_and_keeps_score(self) -> None:
        collection = _CapturingCollection(_docs())
        results = search_similar_cases(_CapturingDb(collection), [0.5], limit=3)
        self.assertEqual(3, len(results))
        for result in results:
            self.assertNotIn("_id", result)
            self.assertNotIn("embedding", result)
        self.assertEqual(0.99, results[0]["score"])

    def test_limit_is_applied(self) -> None:
        collection = _CapturingCollection(_docs())
        results = search_similar_cases(_CapturingDb(collection), [0.5], limit=2)
        self.assertEqual(2, len(results))

    def test_business_filter_and_exclude_build_pipeline(self) -> None:
        collection = _CapturingCollection(_docs())
        search_similar_cases(
            _CapturingDb(collection),
            [0.5],
            business_system_id="procurementops",
            exclude_object_id="PREQ-002",
            limit=2,
        )
        pipeline = collection.last_pipeline or []
        vector_stage = pipeline[0]["$vectorSearch"]
        self.assertEqual({"business_system_id": "procurementops"}, vector_stage["filter"])
        self.assertTrue(
            any(stage.get("$match", {}).get("source_object_id") == {"$ne": "PREQ-002"} for stage in pipeline)
        )

    def test_aggregate_failure_returns_empty(self) -> None:
        class _BoomCollection:
            def aggregate(self, _pipeline):
                raise RuntimeError("vector search unsupported")

        class _BoomDb:
            def __getitem__(self, _name):
                return _BoomCollection()

        self.assertEqual([], search_similar_cases(_BoomDb(), [0.5]))


if __name__ == "__main__":
    unittest.main()
