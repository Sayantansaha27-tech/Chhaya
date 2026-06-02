"""Tests for legacy proof-flow route labeling."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app


class LegacyRouteIsolationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)
        response = cls.client.post("/demo/run", params={"mode": "fallback"})
        assert response.status_code == 200, response.text

    def test_demo_routes_are_labeled_legacy(self) -> None:
        response = self.client.get("/demo/status")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(payload["legacy"])
        self.assertIn("legacy proof-of-concept", payload["warning"])

    def test_episode_routes_are_labeled_legacy(self) -> None:
        response = self.client.get("/episodes/EP-REFUND-001/trace")
        payload = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(payload["legacy"])
        self.assertIn("not part of the primary Agent BlackBox API", payload["warning"])


if __name__ == "__main__":
    unittest.main()
