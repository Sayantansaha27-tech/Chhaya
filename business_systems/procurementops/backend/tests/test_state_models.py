"""ProcurementOps persisted state model tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.state_migrations import CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION
from business_systems.procurementops.backend.app.state_store import ProcurementOpsStateStore


class StateModelsTest(unittest.TestCase):
    def test_default_state_contains_seed_entities_and_schema_version(self) -> None:
        state = ProcurementOpsStateStore("/tmp/procurementops-state-model-test").default_state()

        self.assertEqual(CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION, state.schema_version)
        self.assertEqual("procurementops", state.system_id)
        self.assertEqual(3, len(state.vendors))
        self.assertEqual(2, len(state.purchase_requisitions))
        self.assertEqual(5, len(state.policies))


if __name__ == "__main__":
    unittest.main()
