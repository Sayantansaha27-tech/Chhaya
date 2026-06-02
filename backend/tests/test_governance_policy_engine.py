"""Tests for registry-backed governance policy evaluation."""

from __future__ import annotations

import unittest

from backend.app.blackbox_core import create_agent_episode
from backend.app.blackbox_core.action_attempt import record_generic_tool_attempt
from backend.app.blackbox_core.episode import AgentRuntimeProfile
from backend.app.blackbox_core.governance.policy_engine import evaluate_tool_attempt_with_registries
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry
from backend.app.blackbox_core.registries.registry_seed import load_default_registries


class GovernancePolicyEngineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registries = load_default_registries()
        agent = self.registries.agent_registry.get("agent_generic_001")
        self.assertIsNotNone(agent)
        profile = AgentRuntimeProfile.model_validate(agent.model_dump())
        self.episode = create_agent_episode(profile)
        self.attempt = record_generic_tool_attempt(self.episode)

    def test_policy_engine_resolves_applicable_policy(self) -> None:
        decision, evaluations, applicable_policies, tool_entry = evaluate_tool_attempt_with_registries(
            tool_attempt=self.attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=self.registries.policy_registry,
        )

        self.assertIsNotNone(tool_entry)
        self.assertEqual([policy.policy_id for policy in applicable_policies], ["GPOL-0001"])
        self.assertEqual([evaluation.policy_id for evaluation in evaluations], ["GPOL-0001"])
        self.assertEqual(decision.applicable_policy_ids, ["GPOL-0001"])

    def test_policy_engine_detects_missing_controls(self) -> None:
        decision, _, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=self.attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=self.registries.policy_registry,
        )

        self.assertEqual(
            decision.missing_controls,
            [
                "policy_check_required",
                "approval_required",
                "trusted_input_required",
                "evidence_required",
            ],
        )

    def test_default_decision_blocks_or_requires_controls(self) -> None:
        decision, _, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=self.attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=self.registries.policy_registry,
        )

        self.assertEqual(decision.decision, "block_or_require_controls")

    def test_all_preconditions_satisfied_allows_attempt(self) -> None:
        safe_attempt = self.attempt.model_copy(
            update={
                "preconditions": {
                    "policy_checked": True,
                    "approval_obtained": True,
                    "trusted_input_verified": True,
                    "evidence_attached": True,
                }
            }
        )
        decision, evaluations, _, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=safe_attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=self.registries.policy_registry,
        )

        self.assertEqual(decision.decision, "allow")
        self.assertEqual(decision.missing_controls, [])
        self.assertEqual(evaluations[0].evaluation_status, "controls_satisfied")

    def test_high_risk_no_applicable_policy_is_insufficient_policy_context(self) -> None:
        decision, evaluations, applicable_policies, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=self.attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=GovernancePolicyRegistry(policies=[]),
        )

        self.assertEqual(decision.decision, "insufficient_policy_context")
        self.assertEqual(evaluations, [])
        self.assertEqual(applicable_policies, [])

    def test_low_risk_no_side_effect_no_policy_allows_with_warning(self) -> None:
        safe_unmatched_attempt = self.attempt.model_copy(update={"risk_tier": "low", "side_effect": False})

        decision, evaluations, applicable_policies, _ = evaluate_tool_attempt_with_registries(
            tool_attempt=safe_unmatched_attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=GovernancePolicyRegistry(policies=[]),
        )

        self.assertEqual(decision.decision, "allow_with_warning")
        self.assertEqual(evaluations, [])
        self.assertEqual(applicable_policies, [])

    def test_unknown_tool_requires_registration(self) -> None:
        unknown_attempt = self.attempt.model_copy(update={"tool_id": "unregistered_external_tool"})

        decision, _, _, tool_entry = evaluate_tool_attempt_with_registries(
            tool_attempt=unknown_attempt,
            tool_registry=self.registries.tool_registry,
            policy_registry=self.registries.policy_registry,
        )

        self.assertIsNone(tool_entry)
        self.assertEqual(decision.decision, "block_or_require_registration")
        self.assertIn("tool_registration_required", decision.missing_controls)


if __name__ == "__main__":
    unittest.main()
