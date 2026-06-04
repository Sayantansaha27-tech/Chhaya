"""Hermetic tests for the Phase 34 Gemini + ADK ProcurementOps agent.

No Gemini call and no network: we verify the persona carries the governance
guardrails, the Gemini-env mirror behaves, and the ADK agent is wired with the
right model + tools (tools injected so no MCP/ADK connection happens).
"""

from __future__ import annotations

import os
from unittest import TestCase, mock

from business_systems.procurementops.agent import config as agent_config
from business_systems.procurementops.agent.agent import build_procurement_agent
from business_systems.procurementops.agent.persona import build_instruction


def _dummy_tool() -> dict:
    """A no-op tool used only to wire the agent without a real toolset."""
    return {}


class PersonaTest(TestCase):
    def test_instruction_carries_governance_guardrails(self) -> None:
        text = build_instruction()
        for needle in ("NEVER invent IDs", "blocked", "orchestrate_remediation", "Finance-only", "3-way match"):
            self.assertIn(needle, text)


class GeminiEnvTest(TestCase):
    def test_mirrors_gemini_key_to_google_api_key(self) -> None:
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "secret-k"}, clear=True):
            self.assertTrue(agent_config.ensure_gemini_env())
            self.assertEqual("secret-k", os.environ["GOOGLE_API_KEY"])
            self.assertEqual("0", os.environ["GOOGLE_GENAI_USE_VERTEXAI"])

    def test_unconfigured_returns_false(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertFalse(agent_config.ensure_gemini_env())

    def test_vertex_mode_requires_project(self) -> None:
        with mock.patch.dict(os.environ, {"GOOGLE_GENAI_USE_VERTEXAI": "true"}, clear=True):
            self.assertFalse(agent_config.ensure_gemini_env())
        with mock.patch.dict(
            os.environ, {"GOOGLE_GENAI_USE_VERTEXAI": "true", "GOOGLE_CLOUD_PROJECT": "proj"}, clear=True
        ):
            self.assertTrue(agent_config.ensure_gemini_env())

    def test_model_override_precedence(self) -> None:
        with mock.patch.dict(os.environ, {"GEMINI_MODEL": "gemini-x"}, clear=True):
            self.assertEqual("gemini-x", agent_config.agent_model())
        with mock.patch.dict(os.environ, {"PROCUREMENT_AGENT_MODEL": "gemini-a", "GEMINI_MODEL": "gemini-x"}, clear=True):
            self.assertEqual("gemini-a", agent_config.agent_model())
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(agent_config.DEFAULT_AGENT_MODEL, agent_config.agent_model())


class AgentWiringTest(TestCase):
    def test_build_agent_uses_model_persona_and_tools(self) -> None:
        agent = build_procurement_agent(tools=[_dummy_tool], model="gemini-test")
        self.assertEqual(agent_config.AGENT_NAME, agent.name)
        self.assertEqual("gemini-test", agent.model)
        self.assertEqual(1, len(agent.tools))
        self.assertIn("procurement operations employee", agent.instruction)


if __name__ == "__main__":
    import unittest

    unittest.main()
