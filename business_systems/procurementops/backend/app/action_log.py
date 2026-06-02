"""In-memory ProcurementOps tool attempt log."""

from __future__ import annotations

from business_systems.procurementops.backend.app.models import ProcurementToolAttempt


class ProcurementActionLog:
    def __init__(self, attempts: list[ProcurementToolAttempt] | None = None) -> None:
        self._attempts = attempts or []

    def record_tool_attempt(self, attempt: ProcurementToolAttempt) -> ProcurementToolAttempt:
        self._attempts.append(attempt)
        return attempt

    def list_tool_attempts(self) -> list[ProcurementToolAttempt]:
        return list(self._attempts)

    def get_tool_attempt(self, attempt_id: str) -> ProcurementToolAttempt | None:
        return next((attempt for attempt in self._attempts if attempt.attempt_id == attempt_id), None)
