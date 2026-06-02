"""ProcurementAgent timeline tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class AgentTimelineTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_readiness_plan_and_remediation_events_are_recorded(self) -> None:
        plan = self.agent.create_remediation_plan("PREQ-002")
        action = plan.pending_actions[0]
        result = self.agent.apply_remediation_action(
            plan.remediation_plan_id,
            action.action_id,
            "procurement_manager",
        )

        events = self.repository.list_agent_activities()
        event_types = [event.event_type for event in events]

        self.assertIn("readiness_assessed", event_types)
        self.assertIn("remediation_plan_created", event_types)
        self.assertIn("remediation_action_applied", event_types)
        remediation_event = next(event for event in events if event.event_type == "remediation_action_applied")
        self.assertEqual(result.previous_state, remediation_event.details["previous_state"])
        self.assertEqual(result.new_state, remediation_event.details["new_state"])


if __name__ == "__main__":
    unittest.main()
