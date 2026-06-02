"""ProcurementOps repository factory tests."""

from __future__ import annotations

import tempfile
import unittest

from business_systems.procurementops.backend.app.in_memory_repository import InMemoryProcurementOpsRepository
from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository
from business_systems.procurementops.backend.app.repository_factory import create_repository


class RepositoryFactoryTest(unittest.TestCase):
    def test_factory_creates_memory_repository(self) -> None:
        repository = create_repository(storage_mode="memory")

        self.assertIsInstance(repository, InMemoryProcurementOpsRepository)

    def test_factory_creates_local_json_repository(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repository = create_repository(storage_mode="local_json", storage_dir=tmpdir)

            self.assertIsInstance(repository, LocalJsonProcurementOpsRepository)
            self.assertTrue(repository.state_store.state_file.exists())


if __name__ == "__main__":
    unittest.main()
