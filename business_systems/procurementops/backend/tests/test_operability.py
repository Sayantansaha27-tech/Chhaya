"""Tests for Phase 32.4 operability: dashboard, alerts, purchase history, document upload."""

from __future__ import annotations

import base64
import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class OperabilityTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = ProcurementOpsRepository()

    def test_dashboard_summary_shape(self) -> None:
        summary = self.repo.dashboard_summary()
        for key in ("pending_approvals", "open_purchase_orders", "open_rfqs", "top_vendors", "out_of_stock_items"):
            self.assertIn(key, summary)
        self.assertIn("ITEM-RICE", summary["out_of_stock_items"])  # seeded rice stock is 0

    def test_alerts_include_out_of_stock(self) -> None:
        alerts = self.repo.list_alerts()
        types = {a["type"] for a in alerts}
        self.assertIn("out_of_stock", types)

    def test_purchase_history_search_and_filter(self) -> None:
        all_rows = self.repo.search_purchase_history()
        self.assertTrue(len(all_rows) >= 1)
        po = all_rows[0]
        # filter by vendor returns only that vendor
        filtered = self.repo.search_purchase_history(vendor_id=po["vendor_id"])
        self.assertTrue(all(r["vendor_id"] == po["vendor_id"] for r in filtered))
        # text query that matches nothing
        self.assertEqual([], self.repo.search_purchase_history(query="zzz-no-match"))

    def test_document_upload_stores_content(self) -> None:
        content = base64.b64encode(b"vendor quote").decode()
        evidence = self.repo.attach_evidence(
            object_type="purchase_order",
            object_id=self.repo.list_purchase_orders()[0].purchase_order_id,
            evidence_type="quote",
            file_name="quote.txt",
            description="quote",
            attached_by="op",
            content_base64=content,
            content_type="text/plain",
        )
        fetched = self.repo.get_evidence_document(evidence.evidence_id)
        self.assertEqual(content, fetched.content_base64)
        self.assertEqual(b"vendor quote", base64.b64decode(fetched.content_base64))


if __name__ == "__main__":
    unittest.main()
