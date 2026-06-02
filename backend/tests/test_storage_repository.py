"""Tests for governance package storage repository boundary."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.blackbox_core.id_provider import DeterministicIdProvider
from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.blackbox_core.storage import (
    load_core_governance_package,
    save_core_governance_package,
)
from backend.app.blackbox_core.storage_repository import LocalJsonGovernancePackageRepository


class StorageRepositoryTest(unittest.TestCase):
    def test_local_json_repository_saves_loads_lists_and_checks_existence(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        with tempfile.TemporaryDirectory() as temp_dir:
            repository = LocalJsonGovernancePackageRepository(temp_dir)
            output_path = repository.save_package(package)

            self.assertTrue(output_path.endswith("EP-0001_governance_package.json"))
            self.assertTrue(repository.exists("EP-0001"))
            self.assertEqual(repository.load_package("EP-0001").package_id, "GBP-0001")
            self.assertEqual(repository.load_latest_package().episode.episode_id, "EP-0001")
            self.assertEqual(len(repository.list_packages()), 1)

    def test_storage_helpers_delegate_to_repository(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        with tempfile.TemporaryDirectory() as temp_dir:
            save_core_governance_package(package, storage_dir=temp_dir)
            loaded = load_core_governance_package("EP-0001", storage_dir=temp_dir)

            self.assertEqual(loaded.package_id, "GBP-0001")


if __name__ == "__main__":
    unittest.main()
