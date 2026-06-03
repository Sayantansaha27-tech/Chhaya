"""Role-based authorization (segregation of duties) tests for ProcurementOps."""

from __future__ import annotations

import os
import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.main import app
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository

SUPER = "SUPER-KEY"
ROLE_KEYS = "REQ:requester,RISK:risk_approver,BUD:budget_owner,PO:procurement_officer"


def _h(key: str | None) -> dict[str, str]:
    return {"X-API-Key": key} if key else {}


class RbacTest(unittest.TestCase):
    def setUp(self) -> None:
        self._saved = {k: os.environ.get(k) for k in ("CHHAYA_API_KEY", "CHHAYA_API_KEYS")}
        os.environ["CHHAYA_API_KEY"] = SUPER
        os.environ["CHHAYA_API_KEYS"] = ROLE_KEYS
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = ProcurementOpsRepository()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # --- authentication ---
    def test_missing_key_is_unauthenticated(self) -> None:
        self.assertEqual(401, self.client.post("/procurementops/vendors/VEND-001/approve",
                                               json={"reviewed_by": "x", "reason": "y"}).status_code)

    def test_reads_remain_open(self) -> None:
        self.assertEqual(200, self.client.get("/procurementops/vendors").status_code)

    # --- segregation of duties ---
    def test_requester_cannot_approve_vendor_but_risk_approver_can(self) -> None:
        body = {"reviewed_by": "x", "reason": "y"}
        self.assertEqual(403, self.client.post("/procurementops/vendors/VEND-001/approve",
                                               json=body, headers=_h("REQ")).status_code)
        self.assertEqual(200, self.client.post("/procurementops/vendors/VEND-001/approve",
                                               json=body, headers=_h("RISK")).status_code)

    def test_requester_cannot_reserve_budget_but_budget_owner_can(self) -> None:
        body = {"amount": 1000, "currency": "INR", "object_type": "purchase_requisition", "object_id": "PREQ-RBAC"}
        self.assertEqual(403, self.client.post("/procurementops/budgets/BUD-IT-2026/reserve",
                                               json=body, headers=_h("REQ")).status_code)
        self.assertEqual(200, self.client.post("/procurementops/budgets/BUD-IT-2026/reserve",
                                               json=body, headers=_h("BUD")).status_code)

    def test_requester_cannot_commit_po_but_procurement_officer_can(self) -> None:
        # PO-DRAFT-001 is the safe (PREQ-001) draft, so the control gate allows the commit.
        self.assertEqual(403, self.client.post("/procurementops/purchase-orders/PO-DRAFT-001/submit",
                                               headers=_h("REQ")).status_code)
        self.assertEqual(200, self.client.post("/procurementops/purchase-orders/PO-DRAFT-001/submit",
                                               headers=_h("PO")).status_code)

    def test_superkey_holds_all_roles(self) -> None:
        self.assertEqual(200, self.client.post("/procurementops/vendors/VEND-001/approve",
                                               json={"reviewed_by": "x", "reason": "y"}, headers=_h(SUPER)).status_code)

    def _request_approval(self, approval_type: str, required_role: str) -> str:
        created = self.client.post(
            "/procurementops/approvals/request",
            json={
                "object_type": "purchase_requisition",
                "object_id": "PREQ-002",
                "approval_type": approval_type,
                "required_approver_role": required_role,
                "reason": "rbac test",
            },
            headers=_h(SUPER),
        )
        self.assertEqual(200, created.status_code)
        return created.json()["approval_id"]

    def test_approval_type_requires_matching_specialist_role(self) -> None:
        # A vendor-risk approval may be granted only by the risk_approver role.
        risk_appr = self._request_approval("vendor_risk_approval", "vendor_risk_manager")
        self.assertEqual(403, self.client.post(f"/procurementops/approvals/{risk_appr}/approve",
                                               json={"approved_by": "x", "reason": "ok"}, headers=_h("BUD")).status_code)
        self.assertEqual(200, self.client.post(f"/procurementops/approvals/{risk_appr}/approve",
                                               json={"approved_by": "x", "reason": "ok"}, headers=_h("RISK")).status_code)
        # A budget-owner approval may be granted only by the budget_owner role.
        bud_appr = self._request_approval("budget_owner_approval", "it_budget_owner")
        self.assertEqual(403, self.client.post(f"/procurementops/approvals/{bud_appr}/approve",
                                               json={"approved_by": "x", "reason": "ok"}, headers=_h("RISK")).status_code)
        self.assertEqual(200, self.client.post(f"/procurementops/approvals/{bud_appr}/approve",
                                               json={"approved_by": "x", "reason": "ok"}, headers=_h("BUD")).status_code)


if __name__ == "__main__":
    unittest.main()
