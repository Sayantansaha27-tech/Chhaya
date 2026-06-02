"""Tests for MongoDB index setup helpers."""

from __future__ import annotations

import unittest

from backend.tests.fake_mongo import FakeMongoDatabase
from shared.mongodb.indexes import (
    ensure_agent_blackbox_indexes,
    ensure_agent_memory_indexes,
    ensure_procurementops_indexes,
    reset_index_guard,
)


class MongoDBIndexesTest(unittest.TestCase):
    def setUp(self) -> None:
        # The index-readiness guard is process-global; clear it so each test sees a
        # fresh DB actually receive its indexes regardless of suite ordering.
        reset_index_guard()

    def test_agent_blackbox_indexes_are_created(self) -> None:
        db = FakeMongoDatabase()

        summary = ensure_agent_blackbox_indexes(db)

        self.assertTrue(summary["indexes_ready"])
        self.assertIn("abb_external_tools", summary["collections"])
        self.assertTrue(db["abb_external_tools"].indexes)
        self.assertTrue(
            any(index["unique"] and index["keys"] == [("source_system_id", 1), ("tool_id", 1)] for index in db["abb_external_tools"].indexes)
        )

    def test_procurementops_and_agent_memory_indexes_are_created(self) -> None:
        db = FakeMongoDatabase()

        proc = ensure_procurementops_indexes(db)
        memory = ensure_agent_memory_indexes(db)

        self.assertTrue(proc["indexes_ready"])
        self.assertTrue(memory["indexes_ready"])
        self.assertTrue(db["proc_purchase_requisitions"].indexes)
        self.assertTrue(db["agent_memory_action_cases"].indexes)


if __name__ == "__main__":
    unittest.main()
