"""Tests for registry source abstraction."""

from __future__ import annotations

import unittest

from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.blackbox_core.registries.registry_source import LocalSeedRegistrySource


class RegistrySourceTest(unittest.TestCase):
    def test_local_seed_registry_source_loads_default_definitions(self) -> None:
        source = LocalSeedRegistrySource()
        registries = load_default_registries(source)
        status = registries.status()

        self.assertEqual(source.source_type, "local_seed")
        self.assertEqual(registries.source_type, "local_seed")
        self.assertEqual(status.schema_version, "registry.v1")
        self.assertEqual(status.controls, 8)
        self.assertIsNotNone(registries.agent_registry.get("agent_generic_001"))
        self.assertIsNotNone(registries.tool_registry.get("generic_high_risk_tool"))


if __name__ == "__main__":
    unittest.main()
