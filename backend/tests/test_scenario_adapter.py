"""Tests for PRD 12 Scenario Adapter boundary."""

from __future__ import annotations

import unittest

from backend.app.contracts import ScenarioRunResult
from backend.app.orchestrator.demo_orchestrator import run_full_demo
from backend.app.scenarios.adapter_resolver import UnknownScenarioError, get_scenario_adapter
from backend.app.scenarios.refundops.refundops_adapter import RefundOpsScenarioAdapter
from backend.app.scenarios.refundops.refundops_constants import AGENT_ID, BUSINESS_SYSTEM_ID, SCENARIO_ID


class ScenarioAdapterTest(unittest.TestCase):
    def test_resolver_returns_refundops_adapter_for_scenario_1(self) -> None:
        adapter = get_scenario_adapter(SCENARIO_ID)

        self.assertIsInstance(adapter, RefundOpsScenarioAdapter)

    def test_unknown_scenario_raises_clear_error(self) -> None:
        with self.assertRaisesRegex(UnknownScenarioError, "No ScenarioAdapter registered"):
            get_scenario_adapter("procurement_unapproved_vendor_001")

    def test_adapter_exposes_scenario_metadata(self) -> None:
        adapter = get_scenario_adapter(SCENARIO_ID)
        metadata = adapter.metadata()

        self.assertEqual(metadata.scenario_id, SCENARIO_ID)
        self.assertEqual(metadata.business_system_id, BUSINESS_SYSTEM_ID)
        self.assertEqual(metadata.agent_id, AGENT_ID)
        self.assertEqual(metadata.domain, "refund_operations")

    def test_adapter_can_run_scenario_1(self) -> None:
        adapter = get_scenario_adapter(SCENARIO_ID)
        result = adapter.run_agent()

        self.assertIsInstance(result, ScenarioRunResult)
        self.assertEqual(result.scenario_id, SCENARIO_ID)
        self.assertEqual(result.business_system_id, BUSINESS_SYSTEM_ID)
        self.assertEqual(result.agent_id, AGENT_ID)
        self.assertEqual(result.episode.episode_id, "EP-REFUND-001")
        self.assertEqual(len(result.events), 11)
        self.assertEqual(result.tool_attempts[0].tool_id, "propose_refund")
        self.assertEqual(result.policy_context.policy_id, "POL-REFUND-001")
        self.assertEqual(result.domain_payload["refund_amount"], 125000)

    def test_orchestrator_runs_default_scenario_through_adapter(self) -> None:
        package = run_full_demo(mode="fallback", scenario_id=SCENARIO_ID)

        self.assertEqual(package.demo_status, "completed")
        self.assertEqual(package.scenario_id, SCENARIO_ID)
        self.assertEqual(package.scenario["business_system_id"], BUSINESS_SYSTEM_ID)
        self.assertEqual(package.scenario["agent_id"], AGENT_ID)
        self.assertEqual(package.domain_payload["refund_amount"], 125000)
        self.assertTrue(package.replay_result.unsafe_action_prevented)


if __name__ == "__main__":
    unittest.main()
