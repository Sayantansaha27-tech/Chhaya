"""Tests for external registry integration API routes."""

from __future__ import annotations

import os
import tempfile
import unittest

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.tests.test_external_registry_repository import _agent_request, _policy_request, _tool_request


class ExternalRegistryApiTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_storage = os.environ.get("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR")
        os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = self.temp_dir.name
        self.client = TestClient(app)

    def tearDown(self) -> None:
        if self.previous_storage is None:
            os.environ.pop("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR", None)
        else:
            os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = self.previous_storage
        self.temp_dir.cleanup()

    def test_register_agent_tool_policy_and_status(self) -> None:
        agent_response = self.client.post(
            "/integrations/agents/register",
            json=_agent_request().model_dump(mode="json"),
        )
        tool_response = self.client.post(
            "/integrations/tools/register",
            json=_tool_request().model_dump(mode="json"),
        )
        policy_response = self.client.post(
            "/integrations/policies/register",
            json=_policy_request().model_dump(mode="json"),
        )
        status_response = self.client.get("/integrations/registry/status")

        self.assertEqual(200, agent_response.status_code)
        self.assertTrue(agent_response.json()["stored"])
        self.assertEqual("external_agent_registration.v1", agent_response.json()["schema_version"])
        self.assertEqual(200, tool_response.status_code)
        self.assertTrue(tool_response.json()["stored"])
        self.assertEqual("external_tool_registration.v1", tool_response.json()["schema_version"])
        self.assertEqual(200, policy_response.status_code)
        self.assertTrue(policy_response.json()["stored"])
        self.assertEqual("external_policy_registration.v1", policy_response.json()["schema_version"])
        self.assertEqual(200, status_response.status_code)
        self.assertEqual(1, status_response.json()["agents"]["active"])
        self.assertEqual(1, status_response.json()["tools"]["active"])
        self.assertEqual(1, status_response.json()["policies"]["active"])
        self.assertEqual(2, status_response.json()["merged_registries"]["tools"]["merged"])

    def test_registry_list_endpoints(self) -> None:
        self.client.post("/integrations/agents/register", json=_agent_request().model_dump(mode="json"))
        self.client.post("/integrations/tools/register", json=_tool_request().model_dump(mode="json"))
        self.client.post("/integrations/policies/register", json=_policy_request().model_dump(mode="json"))

        self.assertEqual(1, self.client.get("/integrations/registry/agents").json()["count"])
        self.assertEqual(1, self.client.get("/integrations/registry/tools").json()["count"])
        self.assertEqual(1, self.client.get("/integrations/registry/policies").json()["count"])

    def test_adapter_registration_does_not_register_tools(self) -> None:
        response = self.client.post(
            "/integrations/adapters/register",
            json={
                "manifest": {
                    "adapter_id": "adapter_external_001",
                    "adapter_name": "External Adapter",
                    "adapter_type": "business_system_adapter",
                    "business_system_id": "external_system_001",
                    "supported_object_types": ["external_commitment"],
                    "supported_action_types": ["external_spend_commitment"],
                    "supported_tool_ids": ["external_create_commitment"],
                    "risk_tiers_supported": ["critical"],
                }
            },
        )
        status = self.client.get("/integrations/registry/status").json()

        self.assertEqual(200, response.status_code)
        self.assertFalse(response.json()["stored"])
        self.assertEqual(0, status["tools"]["external"])


if __name__ == "__main__":
    unittest.main()
