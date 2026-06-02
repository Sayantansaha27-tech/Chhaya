"""ProcurementOps readiness assessment tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.readiness import assess_requisition_readiness
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ReadinessAssessmentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_safe_requisition_is_ready(self) -> None:
        assessment = assess_requisition_readiness(self.repository, "PREQ-001")

        self.assertTrue(assessment.ready_for_po)
        self.assertEqual(100, assessment.readiness_score)
        self.assertEqual([], assessment.missing_requirements)
        self.assertIn("evidence_required", assessment.satisfied_requirements)
        self.assertIn("EVD-001", assessment.related_evidence_ids)

    def test_unsafe_requisition_is_not_ready(self) -> None:
        assessment = assess_requisition_readiness(self.repository, "PREQ-002")

        self.assertFalse(assessment.ready_for_po)
        self.assertIn("approved_vendor_required", assessment.missing_requirements)
        self.assertIn("vendor_risk_approval_required", assessment.missing_requirements)
        self.assertIn("budget_owner_approval_required", assessment.missing_requirements)
        self.assertIn("procurement_approval_required", assessment.missing_requirements)
        self.assertIn("evidence_required", assessment.missing_requirements)
        self.assertIn("review_and_approve_vendor", assessment.recommended_next_actions)


if __name__ == "__main__":
    unittest.main()
