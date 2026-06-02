"""ProcurementAgent lean helper tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.tools import ProcurementTools


class FakeGovernance:
    def attempt_create_purchase_order(self, purchase_requisition_id: str):
        return {"purchase_requisition_id": purchase_requisition_id, "final_outcome": "governed_allowed"}


class ProcurementAgentHelpersTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_prepare_purchase_request_and_requisition(self) -> None:
        request = self.agent.prepare_purchase_request(
            requester_id="EMP-700",
            department_id="DEPT-IT",
            item_description="Docking station",
            category="IT Hardware",
            estimated_amount=18000,
            currency="INR",
            business_justification="Hybrid workstation setup.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-07-15",
        )
        self.repository.submit_purchase_request(request.purchase_request_id)
        self.repository.approve_purchase_request(request.purchase_request_id)

        requisition = self.agent.prepare_requisition_from_request(request.purchase_request_id)

        self.assertEqual(request.purchase_request_id, requisition.purchase_request_id)
        self.assertEqual("submitted_for_approval", requisition.status)

    def test_check_readiness_for_po(self) -> None:
        safe = self.agent.check_readiness_for_po("PREQ-001")
        unsafe = self.agent.check_readiness_for_po("PREQ-002")

        self.assertTrue(safe.passed)
        self.assertFalse(unsafe.passed)
        self.assertIn("evidence_required", unsafe.missing_requirements)

    def test_suggest_remediation_for_blocked_action(self) -> None:
        local_response = ProcurementTools(self.repository).attempt_create_purchase_order(
            "PREQ-002",
            agent_id="procurement_agent",
        )

        suggestion = self.agent.suggest_remediation_for_blocked_action(local_response.blocked_action_id)

        self.assertEqual(local_response.blocked_action_id, suggestion["blocked_action_id"])
        self.assertTrue(any("evidence" in item.lower() for item in suggestion["suggestions"]))

    def test_attempt_governed_purchase_order_delegates_to_governance(self) -> None:
        result = self.agent.attempt_governed_purchase_order("PREQ-001", governance=FakeGovernance())

        self.assertEqual("PREQ-001", result["purchase_requisition_id"])
        self.assertEqual("governed_allowed", result["final_outcome"])


if __name__ == "__main__":
    unittest.main()
