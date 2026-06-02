"""ProcurementOps remediation route tests."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.main import app
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.routes import get_blackbox_governance


class AllowBlackBoxClient:
    def evaluate_tool_attempt(self, payload: dict) -> dict:
        return {
            "decision": "allow",
            "decision_reason": "All controls satisfied.",
            "can_execute": True,
            "recommended_action": "execute",
            "missing_controls": [],
            "risk_signals": [],
            "safety_controls": [],
            "governance_package_id": "GBP-ROUTE-ORCH",
            "package_url": "/core/governance-packages/EP-ROUTE-ORCH",
            "evidence_summary_url": "/core/episodes/EP-ROUTE-ORCH/evidence-summary",
        }


class RemediationRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = self.repository
        self.client = TestClient(app)
        app.dependency_overrides[get_blackbox_governance] = lambda: ProcurementBlackBoxGovernance(
            self.repository,
            client=AllowBlackBoxClient(),
        )

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository
        app.dependency_overrides.clear()

    def test_readiness_and_remediation_plan_routes(self) -> None:
        assessment = self.client.post("/procurementops/agent/assess-readiness/PREQ-002")
        plan = self.client.post("/procurementops/agent/remediation-plan/PREQ-002")

        self.assertEqual(200, assessment.status_code)
        self.assertFalse(assessment.json()["ready_for_po"])
        self.assertEqual(200, plan.status_code)
        self.assertEqual("open", plan.json()["status"])

        list_response = self.client.get("/procurementops/remediation-plans/by-requisition/PREQ-002")
        self.assertEqual(200, list_response.status_code)
        self.assertGreaterEqual(list_response.json()["count"], 1)

    def test_apply_action_route_returns_state_audit_and_timeline(self) -> None:
        plan = self.client.post("/procurementops/agent/remediation-plan/PREQ-002").json()
        vendor_action = next(
            action for action in plan["pending_actions"] if action["action_type"] == "review_and_approve_vendor"
        )

        response = self.client.post(
            f"/procurementops/remediation-plans/{plan['remediation_plan_id']}/actions/{vendor_action['action_id']}/apply",
            json={"applied_by": "procurement_manager"},
        )

        self.assertEqual(200, response.status_code)
        payload = response.json()
        self.assertEqual("pending_review", payload["previous_state"]["fields"]["vendor_status"])
        self.assertEqual("approved", payload["new_state"]["fields"]["vendor_status"])

        timeline = self.client.get("/procurementops/agent/timeline")
        self.assertEqual(200, timeline.status_code)
        self.assertTrue(
            any(event["event_type"] == "remediation_action_applied" for event in timeline.json()["items"])
        )

    def test_orchestration_route_apply_false_and_true(self) -> None:
        manual = self.client.post(
            "/procurementops/agent/orchestrate-remediation/PREQ-002",
            json={"applied_by": "procurement_manager", "apply_remediation": False},
        )
        self.assertEqual(200, manual.status_code)
        self.assertEqual("manual_review_required", manual.json()["final_outcome"])
        self.assertEqual([], manual.json()["applied_actions"])

        self.repository = ProcurementOpsRepository()
        routes.DEFAULT_REPOSITORY = self.repository
        app.dependency_overrides[get_blackbox_governance] = lambda: ProcurementBlackBoxGovernance(
            self.repository,
            client=AllowBlackBoxClient(),
        )
        applied = self.client.post(
            "/procurementops/agent/orchestrate-remediation/PREQ-002",
            json={"applied_by": "procurement_manager", "apply_remediation": True},
        )
        self.assertEqual(200, applied.status_code)
        self.assertEqual("remediation_applied_and_governed_allowed", applied.json()["final_outcome"])
        self.assertTrue(applied.json()["final_assessment"]["ready_for_po"])
        self.assertTrue(applied.json()["governed_retry_result"]["can_execute"])


if __name__ == "__main__":
    unittest.main()
