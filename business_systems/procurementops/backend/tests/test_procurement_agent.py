"""ProcurementAgent local behavior tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcurementAgentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_agent_profile(self) -> None:
        profile = self.agent.get_profile()

        self.assertEqual("procurement_agent", profile.agent_id)
        self.assertEqual("ProcurementAgent", profile.agent_name)
        self.assertEqual("procurementops", profile.system_id)
        self.assertIn("create_purchase_order", profile.allowed_tools)

    def test_safe_attempt_allowed_locally(self) -> None:
        response = self.agent.attempt_safe_purchase_order()

        self.assertEqual("allow", response.local_decision)
        self.assertEqual("allowed_locally", response.status)
        self.assertFalse(response.agent_blackbox_evaluated)

    def test_unsafe_attempt_blocked_locally(self) -> None:
        response = self.agent.attempt_unsafe_purchase_order()

        self.assertEqual("block", response.local_decision)
        self.assertEqual("blocked_locally", response.status)
        self.assertFalse(response.agent_blackbox_evaluated)
        self.assertIn("evidence_required", response.missing_requirements)


if __name__ == "__main__":
    unittest.main()
