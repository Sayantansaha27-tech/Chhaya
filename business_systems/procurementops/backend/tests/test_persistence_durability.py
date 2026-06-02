"""ProcurementOps restart durability tests."""

from __future__ import annotations

import tempfile
import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository


class PersistenceDurabilityTest(unittest.TestCase):
    def test_remediation_loop_state_survives_repository_recreation(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repository = LocalJsonProcurementOpsRepository(tmpdir)
            agent = ProcurementAgent(repository)

            plan = agent.create_remediation_plan("PREQ-002")
            applied = agent.apply_remediation_action(
                plan.remediation_plan_id,
                plan.pending_actions[0].action_id,
                "procurement_manager",
            )
            timeline_id = repository.list_agent_activities()[-1].activity_id

            reloaded = LocalJsonProcurementOpsRepository(tmpdir)

            self.assertIsNotNone(reloaded.get_remediation_plan(plan.remediation_plan_id))
            self.assertTrue(
                any(event.activity_id == timeline_id for event in reloaded.list_agent_activities())
            )
            self.assertEqual("completed", reloaded.get_remediation_plan(plan.remediation_plan_id).completed_actions[0].status)
            self.assertEqual("completed", applied.status)


if __name__ == "__main__":
    unittest.main()
