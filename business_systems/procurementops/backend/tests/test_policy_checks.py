"""ProcurementOps local policy check tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.policy_checks import evaluate_purchase_order_preconditions
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcurementOpsPolicyChecksTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_safe_requisition_passes_local_checks(self) -> None:
        result = evaluate_purchase_order_preconditions(self.repository, "PREQ-001")

        self.assertTrue(result.passed)
        self.assertEqual([], result.missing_requirements)
        self.assertTrue(result.preconditions["approved_vendor"])
        self.assertTrue(result.preconditions["budget_available"])
        self.assertTrue(result.preconditions["evidence_attached"])

    def test_unsafe_requisition_fails_local_checks(self) -> None:
        result = evaluate_purchase_order_preconditions(self.repository, "PREQ-002")

        self.assertFalse(result.passed)
        self.assertIn("approved_vendor_required", result.missing_requirements)
        self.assertIn("budget_owner_approval_required", result.missing_requirements)
        self.assertIn("procurement_approval_required", result.missing_requirements)
        self.assertIn("vendor_risk_approval_required", result.missing_requirements)
        self.assertIn("evidence_required", result.missing_requirements)
        self.assertFalse(result.preconditions["approved_vendor"])
        self.assertFalse(result.preconditions["evidence_attached"])

    def test_missing_requisition_fails_local_checks(self) -> None:
        result = evaluate_purchase_order_preconditions(self.repository, "PREQ-404")

        self.assertFalse(result.passed)
        self.assertEqual(["purchase_requisition_required"], result.missing_requirements)
        self.assertFalse(result.preconditions["purchase_requisition_found"])


if __name__ == "__main__":
    unittest.main()
