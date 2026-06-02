"""Evidence attachment workflow tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class EvidenceWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()

    def test_attach_evidence_to_purchase_request(self) -> None:
        evidence = self.repository.attach_evidence(
            object_type="purchase_request",
            object_id="PRQ-002",
            evidence_type="business_justification",
            file_name="server_capacity_justification.md",
            description="Capacity justification.",
            attached_by="EMP-204",
        )

        self.assertTrue(evidence.evidence_id.startswith("EVD-LOCAL-"))
        self.assertTrue(self.repository.get_purchase_request("PRQ-002").evidence_attached)
        by_object = self.repository.get_evidence_by_object("purchase_request", "PRQ-002")
        self.assertEqual(evidence.evidence_id, by_object[-1].evidence_id)

    def test_attach_evidence_to_requisition_updates_evidence_ids(self) -> None:
        evidence = self.repository.attach_evidence(
            object_type="purchase_requisition",
            object_id="PREQ-002",
            evidence_type="quote",
            file_name="server_quote.pdf",
            description="Supplier quote.",
            attached_by="EMP-204",
        )

        self.assertIn(evidence.evidence_id, self.repository.get_purchase_requisition("PREQ-002").evidence_ids)

    def test_attach_evidence_requires_valid_object(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.attach_evidence(
                object_type="purchase_request",
                object_id="PRQ-404",
                evidence_type="quote",
                file_name="missing.pdf",
                description="Missing object.",
                attached_by="EMP-204",
            )


if __name__ == "__main__":
    unittest.main()
