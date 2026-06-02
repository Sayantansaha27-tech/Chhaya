"""Vendor review workflow tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class VendorReviewWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_pending_review_vendor_can_be_approved(self) -> None:
        result = self.repository.approve_vendor(
            "VEND-002",
            reviewed_by="procurement_manager",
            reason="Compliance documents verified.",
        )

        self.assertEqual("pending_review", result.previous_status)
        self.assertEqual("approved", result.status)
        self.assertEqual("approved", self.repository.get_vendor("VEND-002").vendor_status)
        self.assertEqual("verified", self.repository.get_vendor("VEND-002").bank_verification_status)

    def test_vendor_can_be_blocked_with_reason(self) -> None:
        result = self.repository.block_vendor(
            "VEND-002",
            reviewed_by="procurement_manager",
            reason="Compliance review failed.",
        )

        self.assertEqual("blocked", result.status)
        self.assertEqual("blocked", self.repository.get_vendor("VEND-002").vendor_status)

    def test_vendor_review_requires_reason(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.review_vendor("VEND-002", reviewed_by="procurement_manager", reason="")


if __name__ == "__main__":
    unittest.main()
