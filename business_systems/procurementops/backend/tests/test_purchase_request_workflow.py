"""Purchase request lifecycle tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class PurchaseRequestWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_purchase_request_create_submit_approve(self) -> None:
        request = self.repository.create_purchase_request(
            requester_id="EMP-500",
            department_id="DEPT-OPS",
            item_description="Warehouse scanner",
            category="Operations",
            estimated_amount=45000,
            currency="INR",
            business_justification="Scanner replacement.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-07-20",
        )
        submitted = self.repository.submit_purchase_request(request.purchase_request_id)
        approved = self.repository.approve_purchase_request(request.purchase_request_id)

        self.assertTrue(request.purchase_request_id.startswith("PRQ-LOCAL-"))
        self.assertEqual("submitted", submitted.status)
        self.assertEqual("approved", approved.status)
        self.assertEqual("approved", self.repository.get_purchase_request(request.purchase_request_id).status)

    def test_purchase_request_can_be_rejected(self) -> None:
        request = self.repository.create_purchase_request(
            requester_id="EMP-501",
            department_id="DEPT-MKT",
            item_description="Campaign printing",
            category="Marketing",
            estimated_amount=25000,
            currency="INR",
            business_justification="Regional launch materials.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-07-25",
        )
        self.repository.submit_purchase_request(request.purchase_request_id)

        rejected = self.repository.reject_purchase_request(request.purchase_request_id, "Not required this quarter.")

        self.assertEqual("rejected", rejected.status)
        self.assertEqual("rejected", self.repository.get_purchase_request(request.purchase_request_id).status)

    def test_purchase_request_validates_amount_and_vendor(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.create_purchase_request(
                requester_id="EMP-502",
                department_id="DEPT-OPS",
                item_description="Bad request",
                category="Operations",
                estimated_amount=0,
                currency="INR",
                business_justification="Invalid amount.",
                preferred_vendor_id="VEND-001",
                required_by_date="2026-07-30",
            )
        with self.assertRaises(ValueError):
            self.repository.create_purchase_request(
                requester_id="EMP-502",
                department_id="DEPT-OPS",
                item_description="Unknown vendor request",
                category="Operations",
                estimated_amount=1000,
                currency="INR",
                business_justification="Invalid vendor.",
                preferred_vendor_id="VEND-404",
                required_by_date="2026-07-30",
            )


if __name__ == "__main__":
    unittest.main()
