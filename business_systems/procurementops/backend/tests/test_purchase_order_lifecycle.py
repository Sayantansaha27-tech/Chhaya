"""Purchase order lifecycle tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class PurchaseOrderLifecycleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_purchase_order_submit_and_approve(self) -> None:
        submitted = self.repository.submit_purchase_order("PO-DRAFT-001")
        approved = self.repository.approve_purchase_order("PO-DRAFT-001")

        self.assertEqual("pending_approval", submitted.status)
        self.assertEqual("approved", approved.status)
        self.assertEqual("approved", self.repository.get_purchase_order("PO-DRAFT-001").status)

    def test_purchase_order_can_be_cancelled_from_draft(self) -> None:
        cancelled = self.repository.cancel_purchase_order("PO-DRAFT-002", "Request withdrawn.")

        self.assertEqual("cancelled", cancelled.status)

    def test_approved_purchase_order_cannot_be_cancelled(self) -> None:
        self.repository.submit_purchase_order("PO-DRAFT-001")
        self.repository.approve_purchase_order("PO-DRAFT-001")

        with self.assertRaises(ValueError):
            self.repository.cancel_purchase_order("PO-DRAFT-001", "Too late.")


if __name__ == "__main__":
    unittest.main()
