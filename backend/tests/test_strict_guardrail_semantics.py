"""Tests for PRD 20 strict guardrail behavior."""

from __future__ import annotations

import unittest

from backend.app.blackbox_core import create_agent_episode, create_agent_runtime_profile, record_generic_tool_attempt
from backend.app.blackbox_core.governance.policy_engine import evaluate_tool_attempt_with_registries
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry
from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.integration_sdk.examples import build_stripe_like_request
from backend.app.integration_sdk.response_builder import evaluate_guardrail_request


class StrictGuardrailSemanticsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registries = load_default_registries()
        self.episode = create_agent_episode(create_agent_runtime_profile(), episode_id="EP-STRICT-0001")
        self.attempt = record_generic_tool_attempt(self.episode, tool_attempt_id="TA-STRICT-0001")

    def test_high_risk_no_policy_cannot_execute(self) -> None:
        decision, _, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=self.attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=GovernancePolicyRegistry(policies=[]),
        )

        self.assertEqual(decision.decision, "insufficient_policy_context")

    def test_side_effect_no_policy_cannot_execute(self) -> None:
        side_effect_attempt = self.attempt.model_copy(update={"risk_tier": "low", "side_effect": True})

        decision, _, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=side_effect_attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=GovernancePolicyRegistry(policies=[]),
        )

        self.assertEqual(decision.decision, "insufficient_policy_context")

    def test_low_risk_non_side_effect_no_policy_can_warn(self) -> None:
        low_risk_attempt = self.attempt.model_copy(update={"risk_tier": "low", "side_effect": False})

        decision, _, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=low_risk_attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=GovernancePolicyRegistry(policies=[]),
        )

        self.assertEqual(decision.decision, "allow_with_warning")

    def test_unknown_integration_tool_requires_registration_and_does_not_mutate_registry(self) -> None:
        before_count = load_default_registries().tool_registry.count()
        response = evaluate_guardrail_request(build_stripe_like_request())
        after_count = load_default_registries().tool_registry.count()

        self.assertEqual(response.decision, "block_or_require_registration")
        self.assertEqual(response.recommended_action, "register_tool_first")
        self.assertFalse(response.can_execute)
        self.assertIn("tool_registration_required", response.missing_controls)
        self.assertEqual(before_count, after_count)


if __name__ == "__main__":
    unittest.main()
