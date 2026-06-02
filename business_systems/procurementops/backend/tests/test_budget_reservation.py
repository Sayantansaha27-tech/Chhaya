"""Budget check and reservation workflow tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class BudgetReservationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_budget_check_returns_availability(self) -> None:
        available = self.repository.check_budget("BUD-IT-2026", 75000, "INR", "purchase_requisition", "PREQ-001")
        unavailable = self.repository.check_budget("BUD-IT-2026", 3000000, "INR", "purchase_requisition", "PREQ-002")

        self.assertTrue(available["available"])
        self.assertFalse(unavailable["available"])

    def test_budget_reservation_updates_budget_amounts(self) -> None:
        before = self.repository.get_budget_by_id("BUD-IT-2026")

        reservation = self.repository.reserve_budget(
            "BUD-IT-2026",
            75000,
            "INR",
            "purchase_requisition",
            "PREQ-001",
        )
        after = self.repository.get_budget_by_id("BUD-IT-2026")

        self.assertTrue(reservation.reservation_id.startswith("BRES-LOCAL-"))
        self.assertEqual("reserved", reservation.status)
        self.assertEqual(before.committed_amount + 75000, after.committed_amount)
        self.assertEqual(before.available_amount - 75000, after.available_amount)
        self.assertEqual(1, len(self.repository.list_budget_reservations()))

    def test_budget_reservation_fails_when_insufficient(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.reserve_budget("BUD-IT-2026", 3000000, "INR", "purchase_requisition", "PREQ-002")


if __name__ == "__main__":
    unittest.main()
