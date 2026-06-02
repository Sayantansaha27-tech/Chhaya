"""Tests for Integration SDK models."""

from __future__ import annotations

import unittest
import os
import tempfile

from backend.app.integration_sdk.examples import (
    build_odoo_like_request,
    build_stripe_like_request,
    odoo_adapter_manifest,
    stripe_guardrail_manifest,
)
from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.models import (
    AdapterRegistrationRequest,
    AdapterRegistrationResponse,
    BusinessAdapterManifest,
    GuardrailEvaluationResponse,
    IntegrationSource,
    ToolGuardrailManifest,
)
from backend.app.integration_sdk.response_builder import evaluate_guardrail_request


class IntegrationSdkModelsTest(unittest.TestCase):
    def test_integration_source_can_be_created(self) -> None:
        source = IntegrationSource(
            integration_id="INT-0001",
            integration_name="Example ERP Adapter",
            integration_type="business_system_adapter",
            source_system="generic_erp",
            status="active",
        )

        self.assertEqual(source.integration_id, "INT-0001")

    def test_business_adapter_manifest_can_be_created(self) -> None:
        manifest: BusinessAdapterManifest = odoo_adapter_manifest()

        self.assertEqual(manifest.adapter_type, "business_system_adapter")
        self.assertIn("approve_vendor_bill", manifest.supported_tool_ids)

    def test_tool_guardrail_manifest_can_be_created(self) -> None:
        manifest: ToolGuardrailManifest = stripe_guardrail_manifest()

        self.assertTrue(manifest.requires_pre_execution_evaluation)
        self.assertIn("create_refund", manifest.wrapped_tools)

    def test_guardrail_evaluation_request_can_be_created(self) -> None:
        request = build_odoo_like_request()

        self.assertEqual(request.integration_mode, "business_adapter")
        self.assertEqual(request.tool_attempt.tool_id, "approve_vendor_bill")

    def test_guardrail_evaluation_response_can_be_created(self) -> None:
        response: GuardrailEvaluationResponse = evaluate_guardrail_request(build_stripe_like_request())

        self.assertEqual(response.schema_version, "guardrail_evaluation_response.v1")
        self.assertEqual(response.decision, "block_or_require_registration")
        self.assertFalse(response.can_execute)
        self.assertEqual(response.recommended_action, "register_tool_first")

    def test_adapter_registration_models_can_be_created(self) -> None:
        request = AdapterRegistrationRequest(manifest=odoo_adapter_manifest())
        response = AdapterRegistrationResponse(
            adapter_id=request.manifest.adapter_id,
            registration_status="accepted",
            message="accepted",
        )

        self.assertEqual(response.adapter_id, "adapter_generic_erp_001")

    def test_client_registration_helpers_validate_without_persistence(self) -> None:
        client = BlackBoxClient()
        manifest = odoo_adapter_manifest()
        response = client.register_adapter_manifest(manifest)

        self.assertEqual(response.registration_status, "accepted")
        self.assertFalse(response.stored)

    def test_client_external_registration_helpers_store_locally(self) -> None:
        with tempfile.TemporaryDirectory() as storage_dir:
            old_storage = os.environ.get("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR")
            os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = storage_dir
            try:
                client = BlackBoxClient()
                agent = client.register_agent(
                    {
                        "source_system_id": "sdk_test",
                        "agent_id": "sdk_agent",
                        "agent_name": "SDK Agent",
                        "agent_type": "action_taking_agent",
                        "owner": "sdk",
                        "risk_tier": "high",
                        "allowed_tool_scopes": ["read", "write_request"],
                    }
                )
                tool = client.register_tool(
                    {
                        "source_system_id": "sdk_test",
                        "tool_id": "sdk_tool",
                        "tool_name": "SDK Tool",
                        "action_type": "sdk_action",
                        "risk_tier": "high",
                        "side_effect": True,
                    }
                )
                policy = client.register_policy(
                    {
                        "source_system_id": "sdk_test",
                        "policy_id": "SDK-POL-001",
                        "policy_name": "SDK Policy",
                        "policy_type": "control_policy",
                        "applies_to_action_types": ["sdk_action"],
                        "applies_to_tool_ids": ["sdk_tool"],
                        "applies_to_tool_risk_tiers": ["high"],
                        "required_controls": ["policy_check_required"],
                        "severity_if_violated": "high",
                    }
                )
            finally:
                if old_storage is None:
                    os.environ.pop("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR", None)
                else:
                    os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = old_storage

        self.assertTrue(agent["stored"])
        self.assertTrue(tool["stored"])
        self.assertTrue(policy["stored"])


if __name__ == "__main__":
    unittest.main()
