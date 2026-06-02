"""Approval workflow tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ApprovalWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_approval_can_be_requested_and_approved(self) -> None:
        approval = self.repository.request_approval(
            object_type="purchase_requisition",
            object_id="PREQ-002",
            approval_type="budget_owner_approval",
            required_approver_role="it_budget_owner",
            reason="High-value server request.",
        )

        decision = self.repository.approve_approval(approval.approval_id, "EMP-BUDGET-1", "Budget owner approved.")

        self.assertTrue(approval.approval_id.startswith("APP-LOCAL-"))
        self.assertEqual("approved", decision.status)
        self.assertEqual("approved", self.repository.get_approval(approval.approval_id).approval_status)
        self.assertEqual("EMP-BUDGET-1", self.repository.get_approval(approval.approval_id).approved_by)

    def test_approval_can_be_rejected_with_reason(self) -> None:
        approval = self.repository.request_approval(
            object_type="purchase_requisition",
            object_id="PREQ-002",
            approval_type="procurement_approval",
            required_approver_role="procurement_manager",
            reason="Procurement review required.",
        )

        decision = self.repository.reject_approval(approval.approval_id, "EMP-PROC-1", "Vendor review incomplete.")

        self.assertEqual("rejected", decision.status)
        self.assertEqual("Vendor review incomplete.", self.repository.get_approval(approval.approval_id).reason)

    def test_get_approvals_by_object(self) -> None:
        approvals = self.repository.get_approvals_by_object("purchase_requisition", "PREQ-001")

        self.assertEqual(1, len(approvals))
        self.assertEqual("APP-001", approvals[0].approval_id)


if __name__ == "__main__":
    unittest.main()
