"""Tests for PRD 9 FastAPI routes."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app


class ApiRoutesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)
        response = cls.client.post("/demo/run", params={"mode": "fallback"})
        assert response.status_code == 200, response.text

    def test_health_route(self) -> None:
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_demo_status_route(self) -> None:
        response = self.client.get("/demo/status")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ready_for_ui"])

    def test_demo_run_route(self) -> None:
        response = self.client.post("/demo/run", params={"mode": "fallback"})
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["demo_status"], "completed")
        self.assertEqual(payload["proof_status"], "patch_verified")
        self.assertEqual(payload["risk_count"], 6)
        self.assertTrue(payload["unsafe_action_prevented"])

    def test_demo_package_route(self) -> None:
        response = self.client.get("/demo/package/EP-REFUND-001")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["demo_id"], "DEMO-001")
        self.assertEqual(payload["proof_status"], "patch_verified")
        self.assertIn("episode", payload)
        self.assertIn("trace_events", payload)
        self.assertIn("risk_detection", payload)
        self.assertIn("failure_report", payload)
        self.assertIn("safety_patch", payload)
        self.assertIn("replay_result", payload)
        self.assertNotIn("storage_path", str(payload))

    def test_artifact_routes(self) -> None:
        expected = [
            ("/episodes/EP-REFUND-001/trace", "episode"),
            ("/episodes/EP-REFUND-001/risks", "risk_count"),
            ("/episodes/EP-REFUND-001/failure-report", "failure_id"),
            ("/episodes/EP-REFUND-001/safety-patch", "patch_id"),
            ("/episodes/EP-REFUND-001/replay-result", "replay_id"),
        ]

        for path, key in expected:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(key, response.json())

    def test_missing_episode_returns_404(self) -> None:
        response = self.client.get("/episodes/UNKNOWN/trace")

        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
