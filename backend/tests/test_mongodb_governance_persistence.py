"""Tests for MongoDB-backed Agent BlackBox governance artifact persistence."""

from __future__ import annotations

import unittest

from backend.app.blackbox_core.id_provider import DeterministicIdProvider
from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.persistence.governance_mongo_repository import MongoGovernancePackageRepository
from backend.tests.fake_mongo import FakeMongoDatabase


class MongoDBGovernancePersistenceTest(unittest.TestCase):
    def test_governance_package_and_derived_artifacts_persist(self) -> None:
        db = FakeMongoDatabase()
        repository = MongoGovernancePackageRepository(db=db)
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        output_ref = repository.save_package(package)

        self.assertEqual("mongodb://abb_governance_packages/GBP-0001", output_ref)
        self.assertTrue(repository.exists("EP-0001"))
        self.assertEqual("GBP-0001", repository.load_package("EP-0001").package_id)
        self.assertEqual("EP-0001", repository.load_latest_package().episode.episode_id)
        self.assertEqual(1, len(repository.list_packages()))
        self.assertEqual(1, db["abb_governance_packages"].count_documents({}))
        self.assertEqual(1, db["abb_governance_decisions"].count_documents({}))
        self.assertGreaterEqual(db["abb_tool_attempts"].count_documents({}), 1)
        self.assertGreaterEqual(db["abb_risk_signals"].count_documents({}), 1)
        self.assertGreaterEqual(db["abb_safety_controls"].count_documents({}), 1)
        self.assertEqual(1, db["abb_evidence_summaries"].count_documents({}))
        self.assertEqual(1, db["abb_audit_events"].count_documents({}))


if __name__ == "__main__":
    unittest.main()
