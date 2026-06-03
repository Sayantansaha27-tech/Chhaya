"""Tests for the Phase 32.2 procure-to-pay spine: receipt -> inventory -> invoice -> match -> pay."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcureToPayTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = ProcurementOpsRepository()
        self.po = self.repo.list_purchase_orders()[0]

    def test_goods_receipt_increments_inventory(self) -> None:
        before = self.repo.get_inventory_item("ITEM-RICE").current_stock
        receipt = self.repo.create_goods_receipt(
            self.po.purchase_order_id,
            [{"sku": "ITEM-RICE", "description": "Rice", "quantity": 10}],
            "store_op",
        )
        self.assertTrue(receipt.receipt_id.startswith("GRN-"))
        self.assertEqual(self.po.vendor_id, receipt.vendor_id)
        self.assertEqual(before + 10, self.repo.get_inventory_item("ITEM-RICE").current_stock)

    def test_goods_receipt_unknown_po_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.create_goods_receipt("NOPE", [{"description": "x", "quantity": 1}], "op")

    def test_three_way_match_then_payment(self) -> None:
        self.repo.create_goods_receipt(
            self.po.purchase_order_id, [{"description": "items", "quantity": 1}], "op"
        )
        invoice = self.repo.create_invoice(
            self.po.purchase_order_id, "VINV-1", self.po.amount, "2026-07-15"
        )
        matched = self.repo.match_invoice(invoice.invoice_id)
        self.assertEqual("matched", matched.status)
        self.assertTrue(matched.match_result["amount_matches"])
        self.assertTrue(matched.match_result["goods_receipt_found"])

        approved = self.repo.approve_invoice(invoice.invoice_id)
        self.assertEqual("approved", approved.payment_status)

        paid = self.repo.record_invoice_payment(invoice.invoice_id, self.po.amount)
        self.assertEqual("paid", paid.payment_status)
        self.assertEqual(self.po.amount, paid.paid_amount)

    def test_match_fails_without_goods_receipt(self) -> None:
        invoice = self.repo.create_invoice(
            self.po.purchase_order_id, "VINV-2", self.po.amount, "2026-07-15"
        )
        matched = self.repo.match_invoice(invoice.invoice_id)
        self.assertEqual("mismatched", matched.status)
        # cannot approve a mismatched invoice for payment
        with self.assertRaises(ValueError):
            self.repo.approve_invoice(invoice.invoice_id)

    def test_partial_payment_tracks_status(self) -> None:
        self.repo.create_goods_receipt(self.po.purchase_order_id, [{"description": "x", "quantity": 1}], "op")
        invoice = self.repo.create_invoice(self.po.purchase_order_id, "VINV-3", self.po.amount, "2026-07-15")
        self.repo.match_invoice(invoice.invoice_id)
        self.repo.approve_invoice(invoice.invoice_id)
        partial = self.repo.record_invoice_payment(invoice.invoice_id, self.po.amount / 2)
        self.assertEqual("partially_paid", partial.payment_status)


if __name__ == "__main__":
    unittest.main()
