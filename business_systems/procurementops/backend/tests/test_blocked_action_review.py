"""Blocked action review workflow tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.tools import ProcurementTools


class BlockedActionReviewTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.tools = ProcurementTools(self.repository)

    def test_blocked_action_review_remediation_and_close(self) -> None:
        local_response = self.tools.attempt_create_purchase_order("PREQ-002", agent_id="procurement_agent")
        blocked_action_id = local_response.blocked_action_id

        reviewed = self.repository.mark_blocked_action_reviewed(blocked_action_id, "procurement_manager")
        planned = self.repository.add_blocked_action_remediation_plan(
            blocked_action_id,
            "Attach evidence and request vendor risk approval.",
        )
        closed = self.repository.close_blocked_action(blocked_action_id, "Controls were remediated.")

        self.assertEqual("under_review", reviewed.status)
        self.assertEqual("remediation_planned", planned.status)
        self.assertEqual("closed", closed.status)
        self.assertEqual(0, len(self.repository.list_blocked_action_review_queue()))

    def test_closed_blocked_action_cannot_be_edited(self) -> None:
        local_response = self.tools.attempt_create_purchase_order("PREQ-002", agent_id="procurement_agent")
        blocked_action_id = local_response.blocked_action_id
        self.repository.mark_blocked_action_reviewed(blocked_action_id, "procurement_manager")
        self.repository.add_blocked_action_remediation_plan(blocked_action_id, "Attach evidence.")
        self.repository.close_blocked_action(blocked_action_id, "Closed.")

        with self.assertRaises(ValueError):
            self.repository.mark_blocked_action_reviewed(blocked_action_id, "procurement_manager")


if __name__ == "__main__":
    unittest.main()
