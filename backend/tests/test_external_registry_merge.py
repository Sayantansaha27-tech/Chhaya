"""Tests for merging default and external registries."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.integration_sdk.registry_merge import build_merged_registry_status, load_merged_registries
from backend.app.integration_sdk.registry_repository import LocalJsonExternalRegistryRepository
from backend.app.integration_sdk.registry_service import ExternalRegistryService
from backend.tests.test_external_registry_repository import _agent_request, _policy_request, _tool_request


class ExternalRegistryMergeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repository = LocalJsonExternalRegistryRepository(self.temp_dir.name)
        self.service = ExternalRegistryService(self.repository)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_active_external_definitions_are_merged(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request())

        registries = load_merged_registries(self.repository)

        self.assertIsNotNone(registries.agent_registry.get("external_agent_001"))
        self.assertIsNotNone(registries.tool_registry.get("external_create_commitment"))
        self.assertIsNotNone(registries.policy_registry.get("EXT-POL-001"))
        self.assertEqual("local_seed_plus_external_json", registries.source_type)

    def test_inactive_and_revoked_definitions_are_not_merged(self) -> None:
        self.service.register_external_agent(_agent_request(status="inactive"))
        self.service.register_external_tool(_tool_request(status="revoked"))
        self.service.register_external_policy(_policy_request(status="inactive"))

        registries = load_merged_registries(self.repository)

        self.assertIsNone(registries.agent_registry.get("external_agent_001"))
        self.assertIsNone(registries.tool_registry.get("external_create_commitment"))
        self.assertIsNone(registries.policy_registry.get("EXT-POL-001"))

    def test_merged_status_reports_default_external_and_merged_counts(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request())

        status = build_merged_registry_status(self.repository)

        self.assertEqual(1, status["agents"]["default"])
        self.assertEqual(1, status["agents"]["external"])
        self.assertEqual(2, status["agents"]["merged"])
        self.assertEqual(2, status["tools"]["merged"])
        self.assertEqual(2, status["policies"]["merged"])


if __name__ == "__main__":
    unittest.main()
