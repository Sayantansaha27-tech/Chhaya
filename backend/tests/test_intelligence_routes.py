"""Tests for intelligence API routes."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.intelligence.intelligence_models import IntelligenceArtifact


class IntelligenceRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_does_not_expose_secret(self) -> None:
        response = self.client.get("/intelligence/health")

        self.assertEqual(200, response.status_code)
        payload = response.json()
        self.assertEqual("ok", payload["status"])
        self.assertNotIn("api_key", payload)

    def test_explain_case_returns_artifact(self) -> None:
        artifact = IntelligenceArtifact(
            artifact_id="INTEL-ROUTE-001",
            artifact_type="case_explanation",
            business_system_id="procurementops",
            object_type="purchase_requisition",
            object_id="PREQ-002",
            status="generated",
            structured_output={"case_summary": "summary"},
        )
        with patch("backend.app.api.routes.intelligence.IntelligenceService") as service_cls:
            service_cls.return_value.generate_case_explanation.return_value = artifact
            response = self.client.post(
                "/intelligence/explain-case",
                json={"object_id": "PREQ-002"},
            )

        self.assertEqual(200, response.status_code)
        self.assertEqual("INTEL-ROUTE-001", response.json()["artifact_id"])

    def test_get_missing_artifact_returns_404(self) -> None:
        with patch("backend.app.api.routes.intelligence.IntelligenceService") as service_cls:
            service_cls.return_value.get_artifact.return_value = None
            response = self.client.get("/intelligence/artifacts/UNKNOWN")

        self.assertEqual(404, response.status_code)


if __name__ == "__main__":
    unittest.main()

