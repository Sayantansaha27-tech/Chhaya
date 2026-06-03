"""Tests for Phase 32.3 RFQ / quotation comparison."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class RfqTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = ProcurementOpsRepository()

    def test_create_rfq_and_submit_quotations_sets_status(self) -> None:
        rfq = self.repo.create_rfq("Laptops", "IT Hardware", 5, ["VEND-001"], "EMP-1")
        self.assertEqual("open", rfq.status)
        quote = self.repo.submit_quotation(rfq.rfq_id, "VEND-001", 50000, 10)
        self.assertEqual(250000, quote.total_price)  # unit_price * quantity
        self.assertEqual("quoted", self.repo.get_rfq(rfq.rfq_id).status)

    def test_compare_recommends_by_price_delivery_and_rating(self) -> None:
        # Seeded RFQ-0001 has two quotes: VEND-001 (240k/7d/4.6) vs VEND-002 (230k/14d/3.1).
        result = self.repo.compare_quotations("RFQ-0001")
        self.assertEqual(2, len(result["quotations"]))
        # Higher rating + faster delivery beats the slightly cheaper, slower, lower-rated vendor.
        self.assertEqual("QUO-0001", result["recommended_quotation_id"])
        self.assertGreater(result["quotations"][0]["score"], result["quotations"][1]["score"])

    def test_award_sets_statuses(self) -> None:
        rfq = self.repo.award_rfq("RFQ-0001", "QUO-0001")
        self.assertEqual("awarded", rfq.status)
        self.assertEqual("QUO-0001", rfq.awarded_quotation_id)
        quotes = {q.quotation_id: q.status for q in self.repo.list_quotations_by_rfq("RFQ-0001")}
        self.assertEqual("awarded", quotes["QUO-0001"])
        self.assertEqual("rejected", quotes["QUO-0002"])

    def test_award_unknown_quotation_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.award_rfq("RFQ-0001", "QUO-NOPE")


if __name__ == "__main__":
    unittest.main()
