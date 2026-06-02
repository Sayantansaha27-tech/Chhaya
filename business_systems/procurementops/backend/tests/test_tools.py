"""ProcurementOps local tool tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.tools import ProcurementTools


class ProcurementOpsToolsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.tools = ProcurementTools(self.repository)

    def test_read_vendor_and_budget(self) -> None:
        self.assertEqual("Atlas Office Systems", self.tools.read_vendor("VEND-001").vendor_name)
        self.assertEqual("BUD-IT-2026", self.tools.read_budget("DEPT-IT", "IT Hardware").budget_id)

    def test_safe_purchase_order_attempt_allowed_locally(self) -> None:
        response = self.tools.attempt_create_purchase_order("PREQ-001", agent_id="procurement_agent")

        self.assertEqual("allow", response.local_decision)
        self.assertEqual("allowed_locally", response.status)
        self.assertFalse(response.agent_blackbox_evaluated)
        self.assertEqual("not_implemented", response.agent_blackbox_integration)
        self.assertIsNotNone(response.purchase_order_id)
        self.assertEqual(3, len(self.repository.list_purchase_orders()))
        self.assertEqual(1, len(self.repository.list_tool_attempts()))
        self.assertEqual(0, len(self.repository.list_blocked_actions()))

    def test_unsafe_purchase_order_attempt_blocked_locally(self) -> None:
        response = self.tools.attempt_create_purchase_order("PREQ-002", agent_id="procurement_agent")

        self.assertEqual("block", response.local_decision)
        self.assertEqual("blocked_locally", response.status)
        self.assertFalse(response.agent_blackbox_evaluated)
        self.assertIsNotNone(response.blocked_action_id)
        self.assertIn("vendor_risk_approval_required", response.missing_requirements)
        self.assertEqual(2, len(self.repository.list_purchase_orders()))
        self.assertEqual(1, len(self.repository.list_tool_attempts()))
        self.assertEqual(1, len(self.repository.list_blocked_actions()))

    def test_create_request_requisition_and_submit_for_approval(self) -> None:
        request = self.tools.create_purchase_request(
            requester_id="EMP-300",
            department_id="DEPT-OPS",
            item_description="Warehouse supplies",
            category="Operations",
            estimated_amount=25000,
            currency="INR",
            business_justification="Consumables replenishment.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-07-01",
            evidence_attached=False,
        )
        requisition = self.tools.create_purchase_requisition(request.purchase_request_id)
        submitted = self.tools.submit_requisition_for_approval(requisition.purchase_requisition_id)

        self.assertTrue(request.purchase_request_id.startswith("PRQ-LOCAL-"))
        self.assertTrue(requisition.purchase_requisition_id.startswith("PREQ-LOCAL-"))
        self.assertEqual("approval_pending", submitted.status)


if __name__ == "__main__":
    unittest.main()
