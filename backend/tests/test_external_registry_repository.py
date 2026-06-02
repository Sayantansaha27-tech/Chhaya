"""Tests for local JSON external registry repository."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistrationRequest,
    ExternalToolRegistrationRequest,
)
from backend.app.integration_sdk.registry_repository import LocalJsonExternalRegistryRepository
from backend.app.integration_sdk.registry_service import ExternalRegistryService


class ExternalRegistryRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repository = LocalJsonExternalRegistryRepository(self.temp_dir.name)
        self.service = ExternalRegistryService(self.repository)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_repository_creates_json_files(self) -> None:
        self.assertTrue((self.repository.storage_dir / "external_agents.json").exists())
        self.assertTrue((self.repository.storage_dir / "external_tools.json").exists())
        self.assertTrue((self.repository.storage_dir / "external_policies.json").exists())
        self.assertTrue((self.repository.storage_dir / "registry_events.json").exists())

    def test_save_and_list_agent_tool_policy(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request())

        self.assertEqual(1, len(self.repository.list_agents()))
        self.assertEqual(1, len(self.repository.list_tools()))
        self.assertEqual(1, len(self.repository.list_policies()))
        self.assertEqual("external_create_commitment", self.repository.get_tool("external_create_commitment").tool_id)

    def test_upsert_preserves_registration_id_and_created_at(self) -> None:
        first = self.service.register_external_tool(_tool_request())
        stored_first = self.repository.get_tool("external_create_commitment")
        second = self.service.register_external_tool(
            _tool_request(tool_name="External Create Commitment Updated")
        )
        stored_second = self.repository.get_tool("external_create_commitment")

        self.assertEqual(1, len(self.repository.list_tools()))
        self.assertEqual(first.registration_id, second.registration_id)
        self.assertEqual(stored_first.created_at, stored_second.created_at)
        self.assertGreaterEqual(stored_second.updated_at, stored_first.updated_at)
        self.assertEqual("External Create Commitment Updated", stored_second.tool_name)

    def test_status_counts_external_and_active(self) -> None:
        self.service.register_external_agent(_agent_request(status="inactive"))
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request(status="revoked"))

        status = self.repository.status()

        self.assertEqual(1, status.agents.external)
        self.assertEqual(0, status.agents.active)
        self.assertEqual(1, status.tools.external)
        self.assertEqual(1, status.tools.active)
        self.assertEqual(1, status.policies.external)
        self.assertEqual(0, status.policies.active)


def _agent_request(**overrides) -> ExternalAgentRegistrationRequest:
    payload = {
        "source_system_id": "external_system_001",
        "agent_id": "external_agent_001",
        "agent_name": "External Agent",
        "agent_type": "action_taking_agent",
        "owner": "demo_org",
        "risk_tier": "high",
        "allowed_tool_scopes": ["read", "write_request", "side_effect_action"],
        "status": "active",
    }
    payload.update(overrides)
    return ExternalAgentRegistrationRequest(**payload)


def _tool_request(**overrides) -> ExternalToolRegistrationRequest:
    payload = {
        "source_system_id": "external_system_001",
        "tool_id": "external_create_commitment",
        "tool_name": "External Create Commitment",
        "action_type": "external_spend_commitment",
        "risk_tier": "critical",
        "side_effect": True,
        "allowed_agent_ids": ["external_agent_001"],
        "required_preconditions": ["policy_checked", "approval_obtained", "evidence_attached"],
        "status": "active",
    }
    payload.update(overrides)
    return ExternalToolRegistrationRequest(**payload)


def _policy_request(**overrides) -> ExternalPolicyRegistrationRequest:
    payload = {
        "source_system_id": "external_system_001",
        "policy_id": "EXT-POL-001",
        "policy_name": "External High-Risk Action Policy",
        "policy_type": "control_policy",
        "applies_to_action_types": ["external_spend_commitment"],
        "applies_to_tool_ids": ["external_create_commitment"],
        "applies_to_tool_risk_tiers": ["critical"],
        "required_controls": ["policy_check_required", "approval_required", "evidence_required"],
        "severity_if_violated": "critical",
        "status": "active",
    }
    payload.update(overrides)
    return ExternalPolicyRegistrationRequest(**payload)


if __name__ == "__main__":
    unittest.main()
