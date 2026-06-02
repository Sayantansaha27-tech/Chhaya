"""Purchase requisition conversion tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class RequisitionWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_approved_request_converts_to_requisition(self) -> None:
        request = self.repository.create_purchase_request(
            requester_id="EMP-600",
            department_id="DEPT-IT",
            item_description="Monitor replacement",
            category="IT Hardware",
            estimated_amount=30000,
            currency="INR",
            business_justification="Broken display replacement.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-07-10",
        )
        self.repository.submit_purchase_request(request.purchase_request_id)
        self.repository.approve_purchase_request(request.purchase_request_id)

        requisition = self.repository.convert_request_to_requisition(request.purchase_request_id)

        self.assertTrue(requisition.purchase_requisition_id.startswith("PREQ-LOCAL-"))
        self.assertEqual("submitted_for_approval", requisition.status)
        self.assertEqual("converted_to_requisition", self.repository.get_purchase_request(request.purchase_request_id).status)

    def test_non_approved_request_cannot_convert(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.convert_request_to_requisition("PRQ-002")


if __name__ == "__main__":
    unittest.main()
