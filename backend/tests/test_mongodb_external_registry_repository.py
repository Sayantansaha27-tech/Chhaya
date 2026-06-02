"""Tests for MongoDB-backed external registry persistence."""

from __future__ import annotations

import unittest

from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistrationRequest,
    ExternalToolRegistrationRequest,
)
from backend.app.integration_sdk.registry_mongo_repository import MongoExternalRegistryRepository
from backend.app.integration_sdk.registry_service import ExternalRegistryService
from backend.tests.fake_mongo import FakeMongoDatabase


class MongoDBExternalRegistryRepositoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self.db = FakeMongoDatabase()
        self.repository = MongoExternalRegistryRepository(db=self.db)
        self.service = ExternalRegistryService(self.repository)

    def test_registration_persists_to_mongodb_collections(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request())

        self.assertEqual(1, self.db["abb_external_agents"].count_documents({}))
        self.assertEqual(1, self.db["abb_external_tools"].count_documents({}))
        self.assertEqual(1, self.db["abb_external_policies"].count_documents({}))
        self.assertEqual("external_create_commitment", self.repository.get_tool("external_create_commitment").tool_id)
        self.assertGreaterEqual(self.db["abb_registry_events"].count_documents({}), 3)

    def test_upsert_preserves_registration_identity(self) -> None:
        first = self.service.register_external_tool(_tool_request())
        second = self.service.register_external_tool(_tool_request(tool_name="Updated Tool"))
        stored = self.repository.get_tool("external_create_commitment")

        self.assertEqual(first.registration_id, second.registration_id)
        self.assertEqual(1, self.db["abb_external_tools"].count_documents({}))
        self.assertEqual("Updated Tool", stored.tool_name)
        self.assertEqual("mongodb", self.repository.status().storage_mode)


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
