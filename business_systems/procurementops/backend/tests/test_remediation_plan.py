"""ProcurementOps remediation plan tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class RemediationPlanTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_plan_maps_missing_requirements_to_actions(self) -> None:
        plan = self.agent.create_remediation_plan("PREQ-002")
        action_types = {action.action_type for action in plan.pending_actions}

        self.assertEqual("open", plan.status)
        self.assertIn("review_and_approve_vendor", action_types)
        self.assertIn("request_vendor_risk_approval", action_types)
        self.assertIn("request_budget_owner_approval", action_types)
        self.assertIn("request_procurement_approval", action_types)
        self.assertIn("attach_quote_evidence", action_types)
        self.assertEqual(len(plan.required_actions), len(plan.pending_actions))


if __name__ == "__main__":
    unittest.main()
