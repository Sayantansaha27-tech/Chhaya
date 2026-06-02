"""ProcurementOps read route tests."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app.main import app
from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcurementOpsReadRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = ProcurementOpsRepository()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository

    def test_read_routes_return_200(self) -> None:
        routes = (
            "/procurementops/seed-summary",
            "/procurementops/vendors",
            "/procurementops/vendors/VEND-001",
            "/procurementops/purchase-requests",
            "/procurementops/purchase-requests/PRQ-001",
            "/procurementops/purchase-requisitions",
            "/procurementops/purchase-orders",
            "/procurementops/purchase-orders/PO-DRAFT-001",
            "/procurementops/budgets",
            "/procurementops/budgets/BUD-IT-2026",
            "/procurementops/budgets/by-department/DEPT-IT/IT Hardware",
            "/procurementops/budget-reservations",
            "/procurementops/approvals",
            "/procurementops/approvals/by-object/purchase_requisition/PREQ-001",
            "/procurementops/policies",
            "/procurementops/evidence-documents",
            "/procurementops/evidence-documents/EVD-001",
            "/procurementops/evidence-documents/by-object/purchase_request/PRQ-001",
            "/procurementops/agent/profile",
            "/procurementops/action-attempts",
            "/procurementops/blocked-actions",
            "/procurementops/blocked-actions/review-queue",
        )

        for route in routes:
            with self.subTest(route=route):
                self.assertEqual(200, self.client.get(route).status_code)

    def test_list_routes_use_count_items_shape(self) -> None:
        response = self.client.get("/procurementops/vendors")

        self.assertEqual(200, response.status_code)
        payload = response.json()
        self.assertEqual(3, payload["count"])
        self.assertEqual(3, len(payload["items"]))

    def test_missing_detail_routes_return_404(self) -> None:
        self.assertEqual(404, self.client.get("/procurementops/vendors/VEND-404").status_code)
        self.assertEqual(404, self.client.get("/procurementops/purchase-requests/PRQ-404").status_code)

    def test_agent_attempt_routes_execute_local_behavior(self) -> None:
        safe_response = self.client.post("/procurementops/agent/attempt-safe-po")
        unsafe_response = self.client.post("/procurementops/agent/attempt-unsafe-po")

        self.assertEqual(200, safe_response.status_code)
        self.assertEqual("allow", safe_response.json()["local_decision"])
        self.assertFalse(safe_response.json()["agent_blackbox_evaluated"])

        self.assertEqual(200, unsafe_response.status_code)
        self.assertEqual("block", unsafe_response.json()["local_decision"])
        self.assertFalse(unsafe_response.json()["agent_blackbox_evaluated"])
        self.assertIsNotNone(unsafe_response.json()["blocked_action_id"])

    def test_attempt_and_blocked_action_detail_routes(self) -> None:
        unsafe_response = self.client.post("/procurementops/agent/attempt-unsafe-po").json()

        attempt_response = self.client.get(f"/procurementops/action-attempts/{unsafe_response['attempt_id']}")
        blocked_response = self.client.get(f"/procurementops/blocked-actions/{unsafe_response['blocked_action_id']}")

        self.assertEqual(200, attempt_response.status_code)
        self.assertEqual(unsafe_response["attempt_id"], attempt_response.json()["attempt_id"])
        self.assertEqual(200, blocked_response.status_code)
        self.assertEqual(unsafe_response["blocked_action_id"], blocked_response.json()["blocked_action_id"])

    def test_integration_write_routes_are_not_present(self) -> None:
        forbidden_routes = (
            "/procurementops/tools/create-purchase-order",
            "/procurementops/integrate-with-agent-blackbox",
        )

        for route in forbidden_routes:
            with self.subTest(route=route):
                self.assertEqual(404, self.client.post(route).status_code)


if __name__ == "__main__":
    unittest.main()
