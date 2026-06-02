"""ProcurementOps remediation application tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class RemediationApplicationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_single_mutating_action_records_previous_and_new_state(self) -> None:
        plan = self.agent.create_remediation_plan("PREQ-002")
        action = next(item for item in plan.pending_actions if item.action_type == "review_and_approve_vendor")

        result = self.agent.apply_remediation_action(
            plan.remediation_plan_id,
            action.action_id,
            "procurement_manager",
        )

        self.assertEqual("completed", result.status)
        self.assertTrue(result.simulated_human_action)
        self.assertEqual("vendor", result.previous_state["object_type"])
        self.assertEqual("VEND-002", result.previous_state["object_id"])
        self.assertEqual("pending_review", result.previous_state["fields"]["vendor_status"])
        self.assertEqual("approved", result.new_state["fields"]["vendor_status"])

        timeline_event = self.repository.list_agent_activities()[-1]
        self.assertEqual("remediation_action_applied", timeline_event.event_type)
        self.assertEqual(result.previous_state, timeline_event.details["previous_state"])
        self.assertEqual(result.new_state, timeline_event.details["new_state"])

    def test_apply_all_remediation_actions_makes_unsafe_requisition_ready(self) -> None:
        plan = self.agent.create_remediation_plan("PREQ-002")

        results = self.agent.apply_all_remediation_actions(plan.remediation_plan_id, "procurement_manager")
        assessment = self.agent.assess_readiness("PREQ-002")

        self.assertGreaterEqual(len(results), 5)
        self.assertTrue(all(result.previous_state for result in results))
        self.assertTrue(all(result.new_state for result in results))
        self.assertTrue(assessment.ready_for_po)
        self.assertEqual([], assessment.missing_requirements)


if __name__ == "__main__":
    unittest.main()
