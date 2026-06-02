"""ProcurementOps governed route tests."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.main import app
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.routes import get_blackbox_governance


class RuleBasedBlackBoxClient:
    def register_agent(self, payload: dict) -> dict:
        return {"stored": True, "agent_id": payload["agent_id"]}

    def register_tool(self, payload: dict) -> dict:
        return {"stored": True, "tool_id": payload["tool_id"]}

    def register_policy(self, payload: dict) -> dict:
        return {"stored": True, "policy_id": payload["policy_id"]}

    def evaluate_tool_attempt(self, payload: dict) -> dict:
        preconditions = payload["tool_attempt"]["preconditions"]
        if preconditions["approval_obtained"] and preconditions["evidence_attached"]:
            return {
                "decision": "allow",
                "decision_reason": "All controls satisfied.",
                "can_execute": True,
                "recommended_action": "execute",
                "missing_controls": [],
                "risk_signals": [],
                "safety_controls": [],
                "governance_package_id": "GBP-ROUTE-SAFE",
                "package_url": "/core/governance-packages/EP-ROUTE-SAFE",
                "evidence_summary_url": "/core/episodes/EP-ROUTE-SAFE/evidence-summary",
            }
        return {
            "decision": "block_or_require_controls",
            "decision_reason": "Controls missing.",
            "can_execute": False,
            "recommended_action": "do_not_execute_tool_call",
            "missing_controls": ["approval_required", "evidence_required"],
            "risk_signals": [],
            "safety_controls": [],
            "governance_package_id": "GBP-ROUTE-UNSAFE",
            "package_url": "/core/governance-packages/EP-ROUTE-UNSAFE",
            "evidence_summary_url": "/core/episodes/EP-ROUTE-UNSAFE/evidence-summary",
        }


class GovernedRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = self.repository
        self.client = TestClient(app)
        app.dependency_overrides[get_blackbox_governance] = lambda: ProcurementBlackBoxGovernance(
            self.repository,
            client=RuleBasedBlackBoxClient(),
        )

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository
        app.dependency_overrides.clear()

    def test_register_route(self) -> None:
        response = self.client.post("/procurementops/blackbox/register")

        self.assertEqual(200, response.status_code)
        payload = response.json()
        self.assertEqual("registered", payload["status"])
        self.assertTrue(payload["agent_registration"]["stored"])
        self.assertEqual("create_purchase_order", payload["tool_registration"]["tool_id"])

    def test_governed_safe_and_unsafe_routes(self) -> None:
        safe = self.client.post("/procurementops/blackbox/attempt-safe-po")
        unsafe = self.client.post("/procurementops/blackbox/attempt-unsafe-po")

        self.assertEqual(200, safe.status_code)
        self.assertEqual("governed_allowed", safe.json()["final_outcome"])
        self.assertTrue(safe.json()["agent_blackbox_result"]["agent_blackbox_evaluated"])

        self.assertEqual(200, unsafe.status_code)
        self.assertEqual("governed_blocked", unsafe.json()["final_outcome"])
        self.assertFalse(unsafe.json()["can_execute"])

    def test_governance_result_routes(self) -> None:
        governed = self.client.post("/procurementops/blackbox/attempt-safe-po").json()
        result_id = governed["agent_blackbox_result"]["governance_result_id"]
        attempt_id = governed["local_attempt"]["attempt_id"]

        list_response = self.client.get("/procurementops/blackbox/governance-results")
        detail_response = self.client.get(f"/procurementops/blackbox/governance-results/{result_id}")
        by_attempt_response = self.client.get(f"/procurementops/blackbox/governance-results/by-attempt/{attempt_id}")

        self.assertEqual(200, list_response.status_code)
        self.assertGreaterEqual(list_response.json()["count"], 1)
        self.assertEqual(200, detail_response.status_code)
        self.assertEqual(result_id, detail_response.json()["governance_result_id"])
        self.assertEqual(200, by_attempt_response.status_code)
        self.assertEqual(attempt_id, by_attempt_response.json()["attempt_id"])


if __name__ == "__main__":
    unittest.main()
