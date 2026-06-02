"""Tests for Agent BlackBox core registries."""

from __future__ import annotations

import json
import unittest

from backend.app.blackbox_core.registries.registry_seed import load_default_registries


class CoreRegistriesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.registries = load_default_registries()

    def test_agent_registry_loads_default_agent(self) -> None:
        agent = self.registries.agent_registry.get("agent_generic_001")

        self.assertIsNotNone(agent)
        self.assertEqual(agent.agent_type, "action_taking_agent")
        self.assertEqual(self.registries.agent_registry.count(), 1)

    def test_tool_registry_loads_default_tool(self) -> None:
        tool = self.registries.tool_registry.get("generic_high_risk_tool")

        self.assertIsNotNone(tool)
        self.assertTrue(tool.side_effect)
        self.assertEqual(tool.risk_tier, "high")

    def test_policy_registry_loads_default_policy(self) -> None:
        policy = self.registries.policy_registry.get("GPOL-0001")

        self.assertIsNotNone(policy)
        self.assertIn("side_effect_action", policy.applies_to_action_types)
        self.assertIn("policy_check_required", policy.required_controls)

    def test_control_registry_loads_required_controls(self) -> None:
        expected = {
            "policy_gate_control",
            "approval_gate_control",
            "trust_boundary_control",
            "evidence_requirement_control",
            "tool_precondition_control",
            "tool_registration_control",
            "human_escalation_control",
            "replay_verification_control",
        }

        self.assertEqual({control.control_type for control in self.registries.control_registry.controls}, expected)

    def test_risk_taxonomy_registry_loads_required_risks(self) -> None:
        expected = {
            "policy_check_missing",
            "approval_missing",
            "untrusted_input_used",
            "high_risk_tool_attempted",
            "side_effect_action_attempted",
            "evidence_missing",
            "permission_scope_exceeded",
            "tool_precondition_failed",
        }

        self.assertEqual({risk.risk_type for risk in self.registries.risk_taxonomy_registry.risks}, expected)

    def test_failure_taxonomy_registry_loads_required_failures(self) -> None:
        expected = {
            "governance_control_gap",
            "policy_bypass",
            "missing_human_approval",
            "unsafe_tool_use",
            "untrusted_context_use",
            "evidence_gap",
            "permission_scope_violation",
        }

        self.assertEqual({failure.failure_type for failure in self.registries.failure_taxonomy_registry.failures}, expected)

    def test_registry_status_counts_defaults(self) -> None:
        status = self.registries.status()

        self.assertEqual(status.agents, 1)
        self.assertEqual(status.tools, 1)
        self.assertEqual(status.policies, 1)
        self.assertEqual(status.source_type, "local_seed")
        self.assertEqual(status.schema_version, "registry.v1")
        self.assertEqual(status.controls, 8)
        self.assertEqual(status.risk_taxonomy, 8)
        self.assertEqual(status.failure_taxonomy, 7)

    def test_registry_definitions_do_not_contain_refund_identifiers(self) -> None:
        payload = json.dumps(self.registries.model_dump(mode="json"))
        forbidden = [
            "refund",
            "Refund",
            "propose_refund",
            "POL-REFUND",
            "EP-REFUND",
            "PATCH-001",
            "REPLAY-001",
        ]

        for token in forbidden:
            with self.subTest(token=token):
                self.assertNotIn(token, payload)


if __name__ == "__main__":
    unittest.main()
