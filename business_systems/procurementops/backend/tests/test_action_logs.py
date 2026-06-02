"""ProcurementOps action and blocked-action log tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class ProcurementOpsActionLogsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_attempts_are_recorded_and_retrievable(self) -> None:
        response = self.agent.attempt_safe_purchase_order()

        attempts = self.repository.list_tool_attempts()
        self.assertEqual(1, len(attempts))
        self.assertEqual(response.attempt_id, attempts[0].attempt_id)
        self.assertEqual(response.attempt_id, self.repository.get_tool_attempt(response.attempt_id).attempt_id)

    def test_blocked_actions_are_recorded_and_retrievable(self) -> None:
        response = self.agent.attempt_unsafe_purchase_order()

        blocked_actions = self.repository.list_blocked_actions()
        self.assertEqual(1, len(blocked_actions))
        self.assertEqual(response.blocked_action_id, blocked_actions[0].blocked_action_id)
        self.assertEqual(
            response.blocked_action_id,
            self.repository.get_blocked_action(response.blocked_action_id).blocked_action_id,
        )


if __name__ == "__main__":
    unittest.main()
