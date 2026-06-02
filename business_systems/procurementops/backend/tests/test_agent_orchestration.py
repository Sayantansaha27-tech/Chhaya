"""ProcurementAgent orchestration loop tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class StaticBlackBoxClient:
    def __init__(self, response: dict) -> None:
        self.response = response

    def evaluate_tool_attempt(self, payload: dict) -> dict:
        return self.response


class ProcurementAgentOrchestrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.agent = ProcurementAgent(self.repository)

    def test_orchestration_without_apply_stops_for_manual_review(self) -> None:
        vendor_before = self.repository.get_vendor("VEND-002").model_dump()
        approvals_before = len(self.repository.list_approvals())
        evidence_before = len(self.repository.list_evidence_documents())

        result = self.agent.orchestrate_remediation_loop(
            "PREQ-002",
            "procurement_manager",
            apply_remediation=False,
            governance=_governance(self.repository, _allow_response()),
        )

        self.assertEqual("manual_review_required", result.final_outcome)
        self.assertEqual([], result.applied_actions)
        self.assertIsNone(result.governed_retry_result)
        self.assertEqual(vendor_before, self.repository.get_vendor("VEND-002").model_dump())
        self.assertEqual(approvals_before, len(self.repository.list_approvals()))
        self.assertEqual(evidence_before, len(self.repository.list_evidence_documents()))

    def test_orchestration_with_apply_retries_and_allows_when_blackbox_allows(self) -> None:
        result = self.agent.orchestrate_remediation_loop(
            "PREQ-002",
            "procurement_manager",
            apply_remediation=True,
            governance=_governance(self.repository, _allow_response()),
        )

        self.assertEqual("remediation_applied_and_governed_allowed", result.final_outcome)
        self.assertTrue(result.final_assessment.ready_for_po)
        self.assertTrue(result.governed_retry_result.can_execute)
        self.assertTrue(result.applied_actions)
        self.assertTrue(all(item.previous_state and item.new_state for item in result.applied_actions))

    def test_governed_retry_obeys_blackbox_block_after_remediation(self) -> None:
        result = self.agent.orchestrate_remediation_loop(
            "PREQ-002",
            "procurement_manager",
            apply_remediation=True,
            governance=_governance(self.repository, _block_response()),
        )

        self.assertEqual("remediation_applied_but_governed_blocked", result.final_outcome)
        self.assertTrue(result.final_assessment.ready_for_po)
        self.assertFalse(result.governed_retry_result.can_execute)
        self.assertEqual("block_or_require_controls", result.governed_retry_result.agent_blackbox_result.decision)


def _governance(repository: ProcurementOpsRepository, response: dict) -> ProcurementBlackBoxGovernance:
    return ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient(response))


def _allow_response() -> dict:
    return {
        "decision": "allow",
        "decision_reason": "All controls satisfied.",
        "can_execute": True,
        "recommended_action": "execute",
        "missing_controls": [],
        "risk_signals": [],
        "safety_controls": [],
        "governance_package_id": "GBP-ORCH-ALLOW",
        "package_url": "/core/governance-packages/EP-ORCH-ALLOW",
        "evidence_summary_url": "/core/episodes/EP-ORCH-ALLOW/evidence-summary",
    }


def _block_response() -> dict:
    return {
        "decision": "block_or_require_controls",
        "decision_reason": "Controls still failed in Agent BlackBox.",
        "can_execute": False,
        "recommended_action": "do_not_execute_tool_call",
        "missing_controls": ["approval_required"],
        "risk_signals": [],
        "safety_controls": [],
        "governance_package_id": "GBP-ORCH-BLOCK",
        "package_url": "/core/governance-packages/EP-ORCH-BLOCK",
        "evidence_summary_url": "/core/episodes/EP-ORCH-BLOCK/evidence-summary",
    }


if __name__ == "__main__":
    unittest.main()
