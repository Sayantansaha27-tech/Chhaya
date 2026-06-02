"""Lean ProcurementOps operational route tests."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app.main import app
from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class OperationalRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = ProcurementOpsRepository()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository

    def test_purchase_request_and_requisition_routes(self) -> None:
        created = self.client.post(
            "/procurementops/purchase-requests",
            json={
                "requester_id": "EMP-ROUTE-1",
                "department_id": "DEPT-IT",
                "item_description": "Route test monitor",
                "category": "IT Hardware",
                "estimated_amount": 22000,
                "currency": "INR",
                "business_justification": "Route workflow test.",
                "preferred_vendor_id": "VEND-001",
                "required_by_date": "2026-08-01",
            },
        )
        request_id = created.json()["purchase_request_id"]

        submitted = self.client.post(f"/procurementops/purchase-requests/{request_id}/submit")
        approved = self.client.post(f"/procurementops/purchase-requests/{request_id}/approve")
        converted = self.client.post(f"/procurementops/purchase-requests/{request_id}/convert-to-requisition")

        self.assertEqual(200, created.status_code)
        self.assertEqual("submitted", submitted.json()["status"])
        self.assertEqual("approved", approved.json()["status"])
        self.assertTrue(converted.json()["purchase_requisition_id"].startswith("PREQ-LOCAL-"))

    def test_evidence_approval_budget_and_blocked_review_routes(self) -> None:
        evidence = self.client.post(
            "/procurementops/evidence-documents",
            json={
                "object_type": "purchase_requisition",
                "object_id": "PREQ-002",
                "evidence_type": "quote",
                "file_name": "route_quote.pdf",
                "description": "Route test quote.",
                "attached_by": "EMP-ROUTE-2",
            },
        )
        approval = self.client.post(
            "/procurementops/approvals/request",
            json={
                "object_type": "purchase_requisition",
                "object_id": "PREQ-002",
                "approval_type": "procurement_approval",
                "required_approver_role": "procurement_manager",
                "reason": "Route test approval.",
            },
        )
        budget_check = self.client.post(
            "/procurementops/budgets/BUD-IT-2026/check",
            json={
                "amount": 75000,
                "currency": "INR",
                "object_type": "purchase_requisition",
                "object_id": "PREQ-001",
            },
        )
        unsafe = self.client.post("/procurementops/agent/attempt-unsafe-po").json()
        reviewed = self.client.post(
            f"/procurementops/blocked-actions/{unsafe['blocked_action_id']}/mark-reviewed",
            json={"reviewed_by": "procurement_manager"},
        )

        self.assertEqual(200, evidence.status_code)
        self.assertEqual(200, approval.status_code)
        self.assertEqual(200, budget_check.status_code)
        self.assertTrue(budget_check.json()["available"])
        self.assertEqual(200, reviewed.status_code)
        self.assertEqual("under_review", reviewed.json()["status"])

    def test_budget_reservation_is_idempotent_per_object(self) -> None:
        body = {
            "amount": 10000,
            "currency": "INR",
            "object_type": "purchase_requisition",
            "object_id": "PREQ-IDEMP-1",
        }
        before = self.client.get("/procurementops/budgets/BUD-IT-2026").json()["available_amount"]

        first = self.client.post("/procurementops/budgets/BUD-IT-2026/reserve", json=body)
        second = self.client.post("/procurementops/budgets/BUD-IT-2026/reserve", json=body)
        third = self.client.post("/procurementops/budgets/BUD-IT-2026/reserve", json=body)

        self.assertEqual(200, first.status_code)
        self.assertEqual(200, second.status_code)
        # Repeat reserves return the SAME reservation and do not double-debit the budget.
        self.assertEqual(first.json()["reservation_id"], second.json()["reservation_id"])
        self.assertEqual(first.json()["reservation_id"], third.json()["reservation_id"])
        after = self.client.get("/procurementops/budgets/BUD-IT-2026").json()["available_amount"]
        self.assertEqual(before - 10000, after)
        reservations = self.client.get("/procurementops/budget-reservations").json()["items"]
        matching = [r for r in reservations if r["object_id"] == "PREQ-IDEMP-1"]
        self.assertEqual(1, len(matching))

    def test_attempt_create_po_unknown_requisition_returns_404(self) -> None:
        agent = self.client.post("/procurementops/agent/attempt-create-po/NOPE-404")
        governed = self.client.post("/procurementops/blackbox/attempt-create-po/NOPE-404")
        self.assertEqual(404, agent.status_code)
        self.assertEqual(404, governed.status_code)


if __name__ == "__main__":
    unittest.main()
