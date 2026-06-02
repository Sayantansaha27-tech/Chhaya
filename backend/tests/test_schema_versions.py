"""Tests for schema version fields on public artifacts."""

from __future__ import annotations

import unittest
import os
import tempfile

from backend.app.blackbox_core.evidence_summary import build_evidence_summary
from backend.app.blackbox_core.id_provider import DeterministicIdProvider
from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.integration_sdk.examples import build_stripe_like_request
from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistrationRequest,
    ExternalToolRegistrationRequest,
)
from backend.app.integration_sdk.registry_service import ExternalRegistryService
from backend.app.integration_sdk.response_builder import evaluate_guardrail_request


class SchemaVersionsTest(unittest.TestCase):
    def test_core_artifacts_include_schema_versions(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())
        summary = build_evidence_summary(package)

        self.assertEqual(package.schema_version, "core_governance_package.v1")
        self.assertEqual(package.tool_attempts[0].schema_version, "generic_tool_attempt.v1")
        self.assertEqual(package.governance_decision.schema_version, "governance_decision.v1")
        self.assertEqual(summary.schema_version, "evidence_summary.v1")

    def test_registry_and_integration_artifacts_include_schema_versions(self) -> None:
        status = load_default_registries().status()
        request = build_stripe_like_request()
        response = evaluate_guardrail_request(request)

        self.assertEqual(status.schema_version, "registry.v1")
        self.assertEqual(request.schema_version, "guardrail_evaluation_request.v1")
        self.assertEqual(response.schema_version, "guardrail_evaluation_response.v1")

    def test_external_registry_artifacts_include_schema_versions(self) -> None:
        with tempfile.TemporaryDirectory() as storage_dir:
            old_storage = os.environ.get("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR")
            os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = storage_dir
            try:
                service = ExternalRegistryService()
                agent = service.register_external_agent(
                    ExternalAgentRegistrationRequest(
                        source_system_id="schema_version_test",
                        agent_id="schema_agent",
                        agent_name="Schema Agent",
                        agent_type="action_taking_agent",
                        owner="test",
                        risk_tier="low",
                        allowed_tool_scopes=["read"],
                    )
                )
                tool = service.register_external_tool(
                    ExternalToolRegistrationRequest(
                        source_system_id="schema_version_test",
                        tool_id="schema_tool",
                        tool_name="Schema Tool",
                        action_type="schema_action",
                        risk_tier="low",
                        side_effect=False,
                    )
                )
                policy = service.register_external_policy(
                    ExternalPolicyRegistrationRequest(
                        source_system_id="schema_version_test",
                        policy_id="SCHEMA-POL-001",
                        policy_name="Schema Policy",
                        policy_type="control_policy",
                        applies_to_action_types=["schema_action"],
                        applies_to_tool_ids=["schema_tool"],
                        applies_to_tool_risk_tiers=["low"],
                        required_controls=["policy_check_required"],
                        severity_if_violated="low",
                    )
                )
                status = service.get_external_registry_status()
            finally:
                if old_storage is None:
                    os.environ.pop("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR", None)
                else:
                    os.environ["AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR"] = old_storage

        self.assertEqual("external_agent_registration.v1", agent.schema_version)
        self.assertEqual("external_tool_registration.v1", tool.schema_version)
        self.assertEqual("external_policy_registration.v1", policy.schema_version)
        self.assertEqual("external_registry_status.v1", status.schema_version)


if __name__ == "__main__":
    unittest.main()
