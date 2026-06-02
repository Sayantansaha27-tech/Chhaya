"""ProcurementOps local JSON state store tests."""

from __future__ import annotations

import tempfile
import unittest

from business_systems.procurementops.backend.app.state_store import ProcurementOpsStateStore, validate_state_integrity


class StateStoreTest(unittest.TestCase):
    def test_load_or_initialize_writes_seed_state_when_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ProcurementOpsStateStore(tmpdir)

            state = store.load_or_initialize()

            self.assertTrue(store.state_file.exists())
            self.assertEqual(3, len(state.vendors))

    def test_backup_creates_copy(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            store = ProcurementOpsStateStore(tmpdir)
            store.load_or_initialize()

            backup = store.backup()

            self.assertTrue(backup.exists())
            self.assertIn("procurementops_state_backup_", backup.name)

    def test_integrity_passes_for_seed_state(self) -> None:
        state = ProcurementOpsStateStore("/tmp/procurementops-integrity-test").default_state()

        result = validate_state_integrity(state)

        self.assertEqual("passed", result["status"])
        self.assertEqual([], result["issues"])


if __name__ == "__main__":
    unittest.main()
