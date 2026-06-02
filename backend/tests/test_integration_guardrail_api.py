"""Tests for Integration SDK API routes."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.integration_sdk.examples import build_stripe_like_request, odoo_adapter_manifest


class IntegrationGuardrailApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_integration_health_route(self) -> None:
        response = self.client.get("/integrations/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertIn("tool_guardrail", response.json()["supported_modes"])

    def test_tool_attempt_evaluation_returns_decision(self) -> None:
        request = build_stripe_like_request()
        response = self.client.post(
            "/integrations/tool-attempts/evaluate",
            json=request.model_dump(mode="json"),
        )
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["schema_version"], "guardrail_evaluation_response.v1")
        self.assertEqual(payload["decision"], "block_or_require_registration")
        self.assertFalse(payload["can_execute"])
        self.assertEqual(payload["recommended_action"], "register_tool_first")
        self.assertIn("policy_check_required", payload["missing_controls"])
        self.assertIn("tool_registration_required", payload["missing_controls"])
        self.assertGreaterEqual(len(payload["risk_signals"]), 1)
        self.assertGreaterEqual(len(payload["safety_controls"]), 1)

    def test_adapter_registration_validates_and_echoes(self) -> None:
        response = self.client.post(
            "/integrations/adapters/register",
            json={"manifest": odoo_adapter_manifest().model_dump(mode="json")},
        )
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["registration_status"], "accepted")
        self.assertFalse(payload["stored"])

    def test_odoo_example_returns_payload_without_external_call(self) -> None:
        response = self.client.get("/integrations/examples/odoo")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn("No Odoo connection is made", payload["description"])
        self.assertEqual(payload["request"]["tool_attempt"]["tool_id"], "approve_vendor_bill")

    def test_stripe_example_returns_payload_without_external_call(self) -> None:
        response = self.client.get("/integrations/examples/stripe")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertIn("No Stripe connection is made", payload["description"])
        self.assertEqual(payload["request"]["tool_attempt"]["tool_id"], "stripe_create_refund")


if __name__ == "__main__":
    unittest.main()
