"""Tests for runtime ID providers."""

from __future__ import annotations

import re
import unittest

from backend.app.blackbox_core.id_provider import DeterministicIdProvider, RuntimeIdProvider
from backend.app.blackbox_core.runtime import run_core_governance_smoke


class IdGenerationTest(unittest.TestCase):
    def test_runtime_id_provider_generates_readable_unique_ids(self) -> None:
        provider = RuntimeIdProvider()
        first = provider.episode_id()
        second = provider.episode_id()

        self.assertRegex(first, r"^EP-\d{8}-[A-F0-9]{6}$")
        self.assertRegex(second, r"^EP-\d{8}-[A-F0-9]{6}$")
        self.assertNotEqual(first, second)

    def test_deterministic_provider_keeps_tests_stable(self) -> None:
        provider = DeterministicIdProvider()

        self.assertEqual(provider.episode_id(), "EP-0001")
        self.assertEqual(provider.episode_id(), "EP-0002")
        self.assertEqual(provider.tool_attempt_id(), "TA-0001")

    def test_core_runtime_default_ids_are_not_fixed(self) -> None:
        package = run_core_governance_smoke(save=False)

        self.assertRegex(package.episode.episode_id, re.compile(r"^EP-\d{8}-[A-F0-9]{6}$"))
        self.assertRegex(package.package_id, re.compile(r"^GBP-\d{8}-[A-F0-9]{6}$"))
        self.assertNotEqual(package.episode.episode_id, "EP-0001")
        self.assertNotEqual(package.package_id, "GBP-0001")

    def test_core_runtime_can_use_deterministic_ids(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        self.assertEqual(package.episode.episode_id, "EP-0001")
        self.assertEqual(package.tool_attempts[0].tool_attempt_id, "TA-0001")
        self.assertEqual(package.package_id, "GBP-0001")


if __name__ == "__main__":
    unittest.main()
