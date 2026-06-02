"""ProcurementOps repository tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcurementOpsRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_list_methods_return_seed_data(self) -> None:
        self.assertEqual(3, len(self.repository.list_vendors()))
        self.assertEqual(2, len(self.repository.list_purchase_requests()))
        self.assertEqual(2, len(self.repository.list_purchase_requisitions()))
        self.assertEqual(2, len(self.repository.list_purchase_orders()))
        self.assertEqual(3, len(self.repository.list_budgets()))
        self.assertEqual(3, len(self.repository.list_approvals()))
        self.assertEqual(5, len(self.repository.list_policies()))
        self.assertEqual(2, len(self.repository.list_evidence_documents()))

    def test_get_methods_return_matching_objects(self) -> None:
        self.assertEqual("Atlas Office Systems", self.repository.get_vendor("VEND-001").vendor_name)
        self.assertEqual("DEPT-IT", self.repository.get_purchase_request("PRQ-001").department_id)
        self.assertEqual("VEND-002", self.repository.get_purchase_requisition("PREQ-002").vendor_id)
        self.assertEqual("draft", self.repository.get_purchase_order("PO-DRAFT-002").status)

    def test_get_methods_return_none_for_missing_objects(self) -> None:
        self.assertIsNone(self.repository.get_vendor("VEND-404"))
        self.assertIsNone(self.repository.get_purchase_request("PRQ-404"))
        self.assertIsNone(self.repository.get_purchase_requisition("PREQ-404"))
        self.assertIsNone(self.repository.get_purchase_order("PO-404"))

    def test_seed_summary(self) -> None:
        summary = self.repository.seed_summary()

        self.assertEqual(3, summary.vendors)
        self.assertEqual(5, summary.policies)
        self.assertEqual("not_implemented", summary.agent_blackbox_integration)


if __name__ == "__main__":
    unittest.main()
