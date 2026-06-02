"""Tests for intelligence service with mocked Gemini generation."""

from __future__ import annotations

import json
import unittest

from backend.app.intelligence.gemini_client import GeminiClient
from backend.app.intelligence.gemini_config import GeminiConfig
from backend.app.intelligence.intelligence_memory_loader import IntelligenceMemoryLoader
from backend.app.intelligence.intelligence_models import IntelligenceCaseRequest
from backend.app.intelligence.intelligence_service import IntelligenceService
from backend.app.intelligence.intelligence_storage import IntelligenceArtifactStorage
from backend.tests.fake_mongo import FakeMongoDatabase


class IntelligenceServiceMockedTest(unittest.TestCase):
    def test_mocked_gemini_output_is_parsed_and_stored(self) -> None:
        db = _memory_db()
        service = _service(
            db,
            {
                "case_summary": "The action was blocked for missing controls.",
                "action_attempted": "create_purchase_order",
                "agent_blackbox_decision": "block_or_require_controls",
                "can_execute": False,
                "why_blocked_or_allowed": "Approval was missing.",
                "missing_controls": ["approval_required"],
                "risk_signals": ["missing_control"],
                "remediation_summary": "Request approval.",
                "before_after_comparison": {"before": "not ready", "after": "not provided"},
                "final_status": "blocked",
                "operator_next_steps": ["review approval"],
                "audit_narrative": "Blocked by Agent BlackBox.",
                "confidence_notes": "Grounded in memory.",
                "facts_used": ["decision block_or_require_controls"],
                "interpretations": [],
            },
        )

        artifact = service.generate_case_explanation(IntelligenceCaseRequest(object_id="PREQ-002"))

        self.assertEqual("generated", artifact.status)
        self.assertEqual("parsed", artifact.parse_status)
        self.assertEqual("block_or_require_controls", artifact.structured_output["agent_blackbox_decision"])
        self.assertIsNotNone(service.get_artifact(artifact.artifact_id))

    def test_invalid_json_fallback_stores_raw_text(self) -> None:
        db = _memory_db()
        service = _service(db, "not json")

        artifact = service.generate_case_explanation(IntelligenceCaseRequest(object_id="PREQ-002"))

        self.assertEqual("generated_with_warnings", artifact.status)
        self.assertEqual("failed_json_parse", artifact.parse_status)
        self.assertEqual("not json", artifact.raw_text_output)

    def test_missing_context_creates_context_missing_artifact_without_gemini(self) -> None:
        db = FakeMongoDatabase()
        service = _service(db, {"case_summary": "should not be used"})

        artifact = service.generate_case_explanation(IntelligenceCaseRequest(object_id="UNKNOWN"))

        self.assertEqual("context_missing", artifact.status)
        self.assertEqual([], artifact.source_memory_ids)

    def test_contradictory_output_is_flagged(self) -> None:
        db = _memory_db()
        service = _service(
            db,
            {
                "case_summary": "Contradictory.",
                "agent_blackbox_decision": "allow",
                "can_execute": True,
                "missing_controls": [],
                "final_status": "approved",
            },
        )

        artifact = service.generate_case_explanation(IntelligenceCaseRequest(object_id="PREQ-002"))

        self.assertEqual("generated_with_warnings", artifact.status)
        self.assertTrue(any("decision mismatch" in warning for warning in artifact.warnings))
        self.assertTrue(any("can_execute mismatch" in warning for warning in artifact.warnings))


def _service(db: FakeMongoDatabase, response) -> IntelligenceService:
    text = response if isinstance(response, str) else json.dumps(response)
    config = GeminiConfig(
        provider="gemini",
        configured=True,
        model="gemini-test",
        api_key_source="GEMINI_API_KEY",
        api_key="fake-key",
        vertexai_enabled=False,
        vertex_project=None,
        vertex_location=None,
    )
    return IntelligenceService(
        memory_loader=IntelligenceMemoryLoader(db=db),
        gemini_client=GeminiClient(config=config, generator=lambda _prompt, _config: text),
        storage=IntelligenceArtifactStorage(db=db),
    )


def _memory_db() -> FakeMongoDatabase:
    db = FakeMongoDatabase()
    db["agent_memory_action_cases"].insert_one(
        {
            "memory_id": "MEM-ACTION-PREQ-002",
            "business_system_id": "procurementops",
            "source_object_id": "PREQ-002",
            "decision": "block_or_require_controls",
            "can_execute": False,
            "missing_controls": ["approval_required"],
            "timeline_summary": ["readiness_assessed", "remediation_plan_created"],
            "updated_at": "2026-05-27T00:00:00Z",
        }
    )
    return db


if __name__ == "__main__":
    unittest.main()

