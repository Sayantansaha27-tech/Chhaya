"""In-memory Agent BlackBox governance result log for ProcurementOps."""

from __future__ import annotations

from business_systems.procurementops.backend.app.models import AgentBlackBoxGovernanceResult


class ProcurementGovernanceResultLog:
    def __init__(self) -> None:
        self._results: list[AgentBlackBoxGovernanceResult] = []

    def record_governance_result(
        self,
        result: AgentBlackBoxGovernanceResult,
    ) -> AgentBlackBoxGovernanceResult:
        self._results.append(result)
        return result

    def list_governance_results(self) -> list[AgentBlackBoxGovernanceResult]:
        return list(self._results)

    def get_governance_result(
        self,
        governance_result_id: str,
    ) -> AgentBlackBoxGovernanceResult | None:
        return next(
            (
                result
                for result in self._results
                if result.governance_result_id == governance_result_id
            ),
            None,
        )

    def get_governance_result_for_attempt(
        self,
        attempt_id: str,
    ) -> AgentBlackBoxGovernanceResult | None:
        return next(
            (
                result
                for result in reversed(self._results)
                if result.attempt_id == attempt_id
            ),
            None,
        )
