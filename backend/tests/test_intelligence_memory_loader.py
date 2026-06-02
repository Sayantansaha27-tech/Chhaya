"""Tests for MongoDB memory context loading."""

from __future__ import annotations

import unittest

from backend.app.intelligence.intelligence_memory_loader import IntelligenceMemoryLoader
from backend.app.intelligence.intelligence_models import IntelligenceCaseRequest
from backend.tests.fake_mongo import FakeMongoDatabase


class IntelligenceMemoryLoaderTest(unittest.TestCase):
    def test_loads_context_for_object_memory(self) -> None:
        db = FakeMongoDatabase()
        db["agent_memory_action_cases"].insert_one(
            {
                "memory_id": "MEM-ACTION-PREQ-002",
                "business_system_id": "procurementops",
                "source_object_id": "PREQ-002",
                "decision": "block_or_require_controls",
                "can_execute": False,
                "missing_controls": ["approval_required"],
                "timeline_summary": ["readiness_assessed"],
                "updated_at": "2026-05-27T00:00:00Z",
            }
        )
        db["agent_memory_governance_summaries"].insert_one(
            {
                "memory_id": "MEM-GOV-001",
                "business_system_id": "procurementops",
                "source_object_id": "PREQ-002",
                "episode_id": "EP-001",
                "decision": "block_or_require_controls",
                "can_execute": False,
                "missing_controls": ["approval_required"],
                "updated_at": "2026-05-27T00:00:01Z",
            }
        )
        db["abb_risk_signals"].insert_one(
            {"episode_id": "EP-001", "risk_type": "missing_control"}
        )

        bundle = IntelligenceMemoryLoader(db=db).load_case_context(
            IntelligenceCaseRequest(object_id="PREQ-002")
        )

        self.assertFalse(bundle.context_missing)
        self.assertIn("MEM-ACTION-PREQ-002", bundle.source_memory_ids)
        self.assertEqual("block_or_require_controls", bundle.context_summary["latest_decision"])
        self.assertFalse(bundle.context_summary["latest_can_execute"])
        self.assertIn("missing_control", bundle.context_summary["risk_signals"])
        self.assertIn({"episode_id": {"$in": ["EP-001"]}}, db["abb_risk_signals"].find_queries)

    def test_missing_context_is_explicit(self) -> None:
        bundle = IntelligenceMemoryLoader(db=FakeMongoDatabase()).load_case_context(
            IntelligenceCaseRequest(object_id="UNKNOWN")
        )

        self.assertTrue(bundle.context_missing)
        self.assertEqual([], bundle.source_memory_ids)


if __name__ == "__main__":
    unittest.main()
