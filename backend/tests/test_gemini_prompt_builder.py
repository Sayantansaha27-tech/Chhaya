"""Tests for Gemini prompt guardrails."""

from __future__ import annotations

import unittest

from backend.app.intelligence.gemini_prompts import build_case_explanation_prompt
from backend.app.intelligence.intelligence_models import MemoryContextBundle


class GeminiPromptBuilderTest(unittest.TestCase):
    def test_prompt_includes_grounding_rules_and_context(self) -> None:
        bundle = MemoryContextBundle(
            business_system_id="procurementops",
            object_type="purchase_requisition",
            object_id="PREQ-002",
            source_memory_ids=["MEM-ACTION-PREQ-002"],
            source_collections=["agent_memory_action_cases"],
            context_summary={"latest_decision": "block_or_require_controls"},
        )

        prompt = build_case_explanation_prompt(bundle)

        self.assertIn("Use only the provided MongoDB memory context.", prompt)
        self.assertIn("Do not approve, block, execute, mutate state", prompt)
        self.assertIn("Return only a single JSON object", prompt)
        self.assertIn("PREQ-002", prompt)
        self.assertIn("block_or_require_controls", prompt)


if __name__ == "__main__":
    unittest.main()

