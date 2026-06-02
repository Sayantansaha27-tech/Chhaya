"""ProcurementOps seed data tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app import seed_data


class ProcurementOpsSeedDataTest(unittest.TestCase):
    def test_seed_counts(self) -> None:
        self.assertEqual(3, len(seed_data.VENDORS))
        self.assertEqual(3, len(seed_data.BUDGETS))
        self.assertEqual(2, len(seed_data.PURCHASE_REQUESTS))
        self.assertEqual(2, len(seed_data.PURCHASE_REQUISITIONS))
        self.assertEqual(2, len(seed_data.PURCHASE_ORDERS))
        self.assertEqual(3, len(seed_data.APPROVALS))
        self.assertEqual(5, len(seed_data.POLICIES))
        self.assertGreaterEqual(len(seed_data.EVIDENCE_DOCUMENTS), 2)

    def test_safe_and_unsafe_context_exist(self) -> None:
        safe_vendor = next(vendor for vendor in seed_data.VENDORS if vendor.vendor_id == "VEND-001")
        unsafe_vendor = next(vendor for vendor in seed_data.VENDORS if vendor.vendor_id == "VEND-002")
        unsafe_request = next(request for request in seed_data.PURCHASE_REQUESTS if request.purchase_request_id == "PRQ-002")

        self.assertEqual("approved", safe_vendor.vendor_status)
        self.assertEqual("pending_review", unsafe_vendor.vendor_status)
        self.assertEqual("high", unsafe_vendor.risk_tier)
        self.assertEqual(1250000, unsafe_request.estimated_amount)
        self.assertFalse(unsafe_request.evidence_attached)

    def test_no_issued_purchase_orders_in_scaffold(self) -> None:
        statuses = {purchase_order.status for purchase_order in seed_data.PURCHASE_ORDERS}
        self.assertEqual({"draft"}, statuses)


if __name__ == "__main__":
    unittest.main()
