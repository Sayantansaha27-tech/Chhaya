"""Tests for similar-case retrieval wiring into the intelligence layer."""

from __future__ import annotations

import json
import unittest
from typing import Any

from backend.app.intelligence.gemini_client import GeminiClient
from backend.app.intelligence.gemini_config import GeminiConfig
from backend.app.intelligence.intelligence_memory_loader import IntelligenceMemoryLoader
from backend.app.intelligence.intelligence_models import IntelligenceCaseRequest, MemoryContextBundle
from backend.app.intelligence.intelligence_service import IntelligenceService
from backend.app.intelligence.intelligence_storage import IntelligenceArtifactStorage
from backend.app.intelligence.similar_case_retriever import SimilarCaseRetriever
from backend.tests.fake_mongo import FakeMongoDatabase


def _config() -> GeminiConfig:
    return GeminiConfig(
        provider="gemini",
        configured=True,
        model="gemini-test",
        api_key_source="GEMINI_API_KEY",
        api_key="fake-key",
        vertexai_enabled=False,
        vertex_project=None,
        vertex_location=None,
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
            "search_text": "Procurement action create_purchase_order for requisition PREQ-002. blocked.",
            "updated_at": "2026-05-27T00:00:00Z",
        }
    )
    return db


class _StubRetriever:
    def __init__(self, cases: list[dict[str, Any]]) -> None:
        self._cases = cases

    def retrieve(self, _bundle: MemoryContextBundle) -> list[dict[str, Any]]:
        return self._cases


class SimilarCaseIntelligenceTest(unittest.TestCase):
    def test_similar_cases_flow_into_prompt_and_artifact(self) -> None:
        db = _memory_db()
        captured: dict[str, str] = {}

        def generator(prompt: str, _config) -> str:
            captured["prompt"] = prompt
            return json.dumps({"case_summary": "ok", "agent_blackbox_decision": "block_or_require_controls", "can_execute": False, "missing_controls": ["approval_required"], "final_status": "blocked"})

        service = IntelligenceService(
            memory_loader=IntelligenceMemoryLoader(db=db),
            gemini_client=GeminiClient(config=_config(), generator=generator),
            storage=IntelligenceArtifactStorage(db=db),
            similar_case_retriever=_StubRetriever(
                [{"memory_id": "MEM-ACTION-HIST-PREQ-101", "score": 0.94, "decision": "block_or_require_controls"}]
            ),
        )

        artifact = service.generate_case_explanation(IntelligenceCaseRequest(object_id="PREQ-002"))

        self.assertIn("MEM-ACTION-HIST-PREQ-101", artifact.similar_case_ids)
        self.assertEqual(1, len(artifact.similar_cases))
        self.assertIn("HIST-PREQ-101", captured["prompt"])
        self.assertIn("Similar past governance cases", captured["prompt"])

    def test_retrieve_similar_cases_method(self) -> None:
        db = _memory_db()
        service = IntelligenceService(
            memory_loader=IntelligenceMemoryLoader(db=db),
            gemini_client=GeminiClient(config=_config(), generator=lambda _p, _c: "{}"),
            storage=IntelligenceArtifactStorage(db=db),
            similar_case_retriever=_StubRetriever(
                [{"memory_id": "MEM-ACTION-HIST-PREQ-103", "score": 0.9}]
            ),
        )

        result = service.retrieve_similar_cases(IntelligenceCaseRequest(object_id="PREQ-002"))

        self.assertFalse(result["context_missing"])
        self.assertEqual(["MEM-ACTION-HIST-PREQ-103"], result["similar_case_ids"])

    def test_retriever_uses_case_search_text_for_query(self) -> None:
        db = _memory_db()
        bundle = IntelligenceMemoryLoader(db=db).load_case_context(
            IntelligenceCaseRequest(object_id="PREQ-002")
        )
        seen: dict[str, str] = {}

        class _AggDb:
            def __getitem__(self, _name):
                class _Coll:
                    def aggregate(self, _pipeline):
                        return []

                return _Coll()

        retriever = SimilarCaseRetriever(db=_AggDb())

        def embedder(text: str, _config):
            seen["text"] = text
            return [0.1, 0.2, 0.3]

        retriever.embedder = embedder
        retriever.retrieve(bundle)
        self.assertIn("PREQ-002", seen["text"])


if __name__ == "__main__":
    unittest.main()
