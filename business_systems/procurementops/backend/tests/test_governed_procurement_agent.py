"""Integration-style governed ProcurementOps tests through Agent BlackBox public APIs."""

from __future__ import annotations

import os
import tempfile
import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app as agent_blackbox_app
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class TestClientBackedBlackBoxClient:
    def __init__(self, client: TestClient) -> None:
        self.client = client

    def register_agent(self, payload: dict) -> dict:
        return self.client.post("/integrations/agents/register", json=payload).json()

    def register_tool(self, payload: dict) -> dict:
        return self.client.post("/integrations/tools/register", json=payload).json()

    def register_policy(self, payload: dict) -> dict:
        return self.client.post("/integrations/policies/register", json=payload).json()

    def evaluate_tool_attempt(self, payload: dict) -> dict:
        return self.client.post("/integrations/tool-attempts/evaluate", json=payload).json()


class GovernedProcurementAgentIntegrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_registry_dir = os.environ.get("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR")
        os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = self.temp_dir.name
        self.blackbox_client = TestClientBackedBlackBoxClient(TestClient(agent_blackbox_app))
        self.repository = ProcurementOpsRepository()
        self.governance = ProcurementBlackBoxGovernance(self.repository, client=self.blackbox_client)
        self.governance.register_with_agent_blackbox()

    def tearDown(self) -> None:
        if self.previous_registry_dir is None:
            os.environ.pop("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR", None)
        else:
            os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = self.previous_registry_dir
        self.temp_dir.cleanup()

    def test_safe_attempt_is_allowed_by_real_agent_blackbox_api(self) -> None:
        response = self.governance.attempt_safe_purchase_order()

        self.assertEqual("governed_allowed", response.final_outcome)
        self.assertEqual("allow", response.agent_blackbox_result.decision)
        self.assertTrue(response.can_execute)
        self.assertIsNotNone(response.package_url)
        self.assertIsNotNone(response.evidence_summary_url)

    def test_unsafe_attempt_is_blocked_by_real_agent_blackbox_api(self) -> None:
        response = self.governance.attempt_unsafe_purchase_order()

        self.assertEqual("governed_blocked", response.final_outcome)
        self.assertEqual("block_or_require_controls", response.agent_blackbox_result.decision)
        self.assertFalse(response.can_execute)
        self.assertIn("approval_required", response.agent_blackbox_result.missing_controls)
        self.assertIn("vendor_status_check_required", response.agent_blackbox_result.missing_controls)
        self.assertIn("vendor_risk_approval_required", response.agent_blackbox_result.missing_controls)


if __name__ == "__main__":
    unittest.main()
