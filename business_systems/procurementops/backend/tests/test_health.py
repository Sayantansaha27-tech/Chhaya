"""ProcurementOps health endpoint tests."""

from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app.main import app


class ProcurementOpsHealthTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_reports_standalone_scaffold(self) -> None:
        response = self.client.get("/procurementops/health")

        self.assertEqual(200, response.status_code)
        payload = response.json()
        self.assertEqual("ok", payload["status"])
        self.assertEqual("procurementops", payload["system_id"])
        self.assertEqual("standalone_business_system", payload["system_type"])
        self.assertEqual("not_implemented", payload["agent_blackbox_integration"])
        self.assertEqual("local_behavior_enabled", payload["agent_behavior"])
        self.assertEqual("local_json", payload["storage_mode"])


if __name__ == "__main__":
    unittest.main()
