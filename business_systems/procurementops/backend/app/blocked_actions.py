"""In-memory ProcurementOps blocked action log."""

from __future__ import annotations

from business_systems.procurementops.backend.app.models import BlockedProcurementAction


class BlockedProcurementActionLog:
    def __init__(self, blocked_actions: list[BlockedProcurementAction] | None = None) -> None:
        self._blocked_actions = blocked_actions or []

    def record_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        self._blocked_actions.append(blocked_action)
        return blocked_action

    def list_blocked_actions(self) -> list[BlockedProcurementAction]:
        return list(self._blocked_actions)

    def get_blocked_action(self, blocked_action_id: str) -> BlockedProcurementAction | None:
        return next(
            (blocked_action for blocked_action in self._blocked_actions if blocked_action.blocked_action_id == blocked_action_id),
            None,
        )

    def update_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        for index, existing in enumerate(self._blocked_actions):
            if existing.blocked_action_id == blocked_action.blocked_action_id:
                self._blocked_actions[index] = blocked_action
                return blocked_action
        self._blocked_actions.append(blocked_action)
        return blocked_action
