"""Tests for intelligence artifact persistence."""

from __future__ import annotations

import unittest

from backend.app.intelligence.intelligence_models import IntelligenceArtifact
from backend.app.intelligence.intelligence_storage import IntelligenceArtifactStorage
from backend.tests.fake_mongo import FakeMongoDatabase


class IntelligenceStorageTest(unittest.TestCase):
    def test_artifact_persists_and_latest_can_be_read(self) -> None:
        db = FakeMongoDatabase()
        storage = IntelligenceArtifactStorage(db=db)
        artifact = IntelligenceArtifact(
            artifact_id="INTEL-001",
            artifact_type="case_explanation",
            business_system_id="procurementops",
            object_type="purchase_requisition",
            object_id="PREQ-002",
            source_memory_ids=["MEM-1"],
            source_collections=["agent_memory_action_cases"],
            gemini_model="gemini-test",
            status="generated",
            structured_output={"case_summary": "summary"},
        )

        storage.save_artifact(artifact)

        self.assertEqual("INTEL-001", storage.get_artifact("INTEL-001").artifact_id)
        self.assertEqual("INTEL-001", storage.get_latest_artifact(object_id="PREQ-002").artifact_id)
        self.assertEqual(1, len(storage.list_artifacts(object_id="PREQ-002")))


if __name__ == "__main__":
    unittest.main()

