"""Tests for ProcurementOps MongoDB seed script."""

from __future__ import annotations

import unittest

from backend.tests.fake_mongo import FakeMongoDatabase
from business_systems.procurementops.backend.scripts.seed_mongodb import seed_mongodb


class MongoDBSeedScriptTest(unittest.TestCase):
    def test_seed_mongodb_upserts_seed_data_without_force(self) -> None:
        db = FakeMongoDatabase()

        first = seed_mongodb(db=db)
        second = seed_mongodb(db=db)

        self.assertEqual("seeded_if_empty", first["status"])
        self.assertEqual("seeded_if_empty", second["status"])
        self.assertGreaterEqual(first["entity_counts"]["vendors"], 3)
        self.assertEqual(
            first["entity_counts"]["vendors"],
            second["entity_counts"]["vendors"],
        )

    def test_force_resets_to_seed_and_creates_backup(self) -> None:
        db = FakeMongoDatabase()
        seed_mongodb(db=db)

        result = seed_mongodb(force=True, db=db)

        self.assertEqual("reset_to_seed", result["status"])
        self.assertTrue(result["backup_created"])
        self.assertGreaterEqual(db["proc_state_backups"].count_documents({}), 1)


if __name__ == "__main__":
    unittest.main()
