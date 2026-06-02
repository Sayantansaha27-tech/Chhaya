"""Tests for core audit package and evidence API routes."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.integration_sdk.examples import build_stripe_like_request


class AuditPackageApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)
        cls.smoke_payload = cls.client.post("/core/smoke-run").json()

    def test_core_smoke_run_includes_package_links(self) -> None:
        payload = self.smoke_payload

        self.assertEqual(payload["schema_version"], "core_governance_package.v1")
        self.assertRegex(payload["episode_id"], r"^EP-\d{8}-[A-F0-9]{6}$")
        self.assertRegex(payload["package_id"], r"^GBP-\d{8}-[A-F0-9]{6}$")
        self.assertEqual(payload["package_url"], f"/core/governance-packages/{payload['episode_id']}")
        self.assertEqual(payload["evidence_summary_url"], f"/core/episodes/{payload['episode_id']}/evidence-summary")

    def test_latest_governance_package_route(self) -> None:
        response = self.client.get("/core/governance-packages/latest")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn("package_id", payload)
        self.assertIn("episode", payload)
        self.assertIn("risk_signals", payload)
        self.assertIn("safety_controls", payload)
        self.assertIn("package_url", payload)

    def test_governance_package_by_episode_route(self) -> None:
        episode_id = self.smoke_payload["episode_id"]
        response = self.client.get(f"/core/governance-packages/{episode_id}")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["package_id"], self.smoke_payload["package_id"])
        self.assertEqual(payload["episode_id"], episode_id)
        self.assertEqual(payload["governance_status"], "controls_generated")

    def test_missing_governance_package_returns_404(self) -> None:
        response = self.client.get("/core/governance-packages/EP-MISSING")

        self.assertEqual(response.status_code, 404)
        self.assertIn("Core governance package not found for episode EP-MISSING", response.json()["detail"])

    def test_episode_decision_risks_controls_and_evidence_summary_routes(self) -> None:
        episode_id = self.smoke_payload["episode_id"]
        decision = self.client.get(f"/core/episodes/{episode_id}/decision")
        risks = self.client.get(f"/core/episodes/{episode_id}/risks")
        controls = self.client.get(f"/core/episodes/{episode_id}/controls")
        summary = self.client.get(f"/core/episodes/{episode_id}/evidence-summary")

        self.assertEqual(decision.status_code, 200)
        self.assertEqual(decision.json()["schema_version"], "governance_decision.v1")
        self.assertEqual(decision.json()["decision"], "block_or_require_controls")
        self.assertFalse(decision.json()["can_execute"])

        self.assertEqual(risks.status_code, 200)
        self.assertEqual(risks.json()["risk_count"], 6)

        self.assertEqual(controls.status_code, 200)
        self.assertEqual(controls.json()["control_count"], 5)

        self.assertEqual(summary.status_code, 200)
        payload = summary.json()
        self.assertEqual(payload["schema_version"], "evidence_summary.v1")
        self.assertEqual(payload["attempt_summary"]["tool_attempt_id"], self.smoke_payload["tool_attempt_id"])
        self.assertEqual(payload["decision_summary"]["missing_control_count"], 4)
        self.assertEqual(payload["risk_summary"]["risk_count"], 6)
        self.assertEqual(payload["control_summary"]["control_count"], 5)
        self.assertTrue(payload["audit_readiness"]["package_available"])

    def test_audit_health_route(self) -> None:
        response = self.client.get("/core/audit-health")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["storage_mode"], "local_json")
        self.assertTrue(payload["latest_package_available"])
        self.assertGreaterEqual(payload["package_count"], 1)

    def test_integration_evaluation_includes_package_links(self) -> None:
        request = build_stripe_like_request()
        response = self.client.post(
            "/integrations/tool-attempts/evaluate",
            json=request.model_dump(mode="json"),
        )
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertRegex(payload["governance_package_id"], r"^GBP-\d{8}-[A-F0-9]{6}$")
        self.assertEqual(payload["schema_version"], "guardrail_evaluation_response.v1")
        self.assertEqual(payload["package_url"], "/core/governance-packages/EP-STRIPE-0001")
        self.assertEqual(payload["evidence_summary_url"], "/core/episodes/EP-STRIPE-0001/evidence-summary")


if __name__ == "__main__":
    unittest.main()
