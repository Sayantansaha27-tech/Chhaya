"""Local ProcurementOps ID generation."""

from __future__ import annotations


class ProcurementOpsIdGenerator:
    """Deterministic per-repository counters for local ProcurementOps objects."""

    def __init__(self) -> None:
        self._counters: dict[str, int] = {}

    def _next(self, prefix: str) -> str:
        value = self._counters.get(prefix, 0) + 1
        self._counters[prefix] = value
        return f"{prefix}-{value:04d}"

    def snapshot(self) -> dict[str, int]:
        return dict(self._counters)

    def restore(self, counters: dict[str, int]) -> None:
        self._counters = dict(counters)

    def next_attempt_id(self) -> str:
        return self._next("PROC-ATT")

    def next_blocked_action_id(self) -> str:
        return self._next("PROC-BLOCK")

    def next_governance_result_id(self) -> str:
        return self._next("PROC-GOV")

    def next_guardrail_request_id(self) -> str:
        return self._next("GREQ-PROC")

    def next_context_snapshot_id(self) -> str:
        return self._next("CTX-PROC")

    def next_episode_id(self) -> str:
        return self._next("EP-PROC")

    def next_purchase_request_id(self) -> str:
        return self._next("PRQ-LOCAL")

    def next_purchase_requisition_id(self) -> str:
        return self._next("PREQ-LOCAL")

    def next_purchase_order_id(self) -> str:
        return self._next("PO-DRAFT-LOCAL")

    def next_evidence_id(self) -> str:
        return self._next("EVD-LOCAL")

    def next_approval_id(self) -> str:
        return self._next("APP-LOCAL")

    def next_budget_reservation_id(self) -> str:
        return self._next("BRES-LOCAL")

    def next_readiness_assessment_id(self) -> str:
        return self._next("PRA-LOCAL")

    def next_remediation_plan_id(self) -> str:
        return self._next("REM-PLAN-LOCAL")

    def next_remediation_action_id(self) -> str:
        return self._next("REM-ACT-LOCAL")

    def next_agent_activity_id(self) -> str:
        return self._next("AGACT-LOCAL")
