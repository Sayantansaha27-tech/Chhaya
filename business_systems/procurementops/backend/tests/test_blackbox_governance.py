"""Governed ProcurementOps behavior tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.blackbox_client import AgentBlackBoxUnavailable
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class StaticBlackBoxClient:
    def __init__(self, response: dict | Exception) -> None:
        self.response = response
        self.requests: list[dict] = []

    def register_agent(self, payload: dict) -> dict:
        return {"stored": True, "agent_id": payload["agent_id"]}

    def register_tool(self, payload: dict) -> dict:
        return {"stored": True, "tool_id": payload["tool_id"]}

    def register_policy(self, payload: dict) -> dict:
        return {"stored": True, "policy_id": payload["policy_id"]}

    def evaluate_tool_attempt(self, payload: dict) -> dict:
        self.requests.append(payload)
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class ProcurementBlackBoxGovernanceTest(unittest.TestCase):
    def test_registration_summary(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient(_allow_response()))

        response = governance.register_with_agent_blackbox()

        self.assertEqual("registered", response.status)
        self.assertEqual("procurement_agent", response.agent_registration["agent_id"])
        self.assertEqual("create_purchase_order", response.tool_registration["tool_id"])
        self.assertEqual("PROC-BB-POL-001", response.policy_registration["policy_id"])

    def test_safe_flow_governed_allowed_and_commits_draft_po(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient(_allow_response()))

        response = governance.attempt_safe_purchase_order()

        self.assertEqual("governed_allowed", response.final_outcome)
        self.assertTrue(response.can_execute)
        self.assertEqual("allow", response.agent_blackbox_result.decision)
        self.assertEqual(3, len(repository.list_purchase_orders()))
        self.assertEqual(1, len(repository.list_governance_results()))
        self.assertEqual("/core/governance-packages/EP-PROC-001", response.package_url)

    def test_unsafe_flow_governed_blocked(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient(_block_response()))

        response = governance.attempt_unsafe_purchase_order()

        self.assertEqual("governed_blocked", response.final_outcome)
        self.assertFalse(response.can_execute)
        self.assertEqual("block_or_require_controls", response.agent_blackbox_result.decision)
        self.assertEqual(2, len(repository.list_purchase_orders()))
        self.assertIn("vendor_risk_approval_required", response.agent_blackbox_result.missing_controls)

    def test_registration_required_fails_closed(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(
            repository,
            client=StaticBlackBoxClient(_registration_required_response()),
        )

        response = governance.attempt_safe_purchase_order()

        self.assertEqual("registration_required", response.final_outcome)
        self.assertFalse(response.can_execute)
        self.assertEqual("block_or_require_registration", response.agent_blackbox_result.decision)
        self.assertEqual(1, len(repository.list_blocked_actions()))

    def test_agent_blackbox_unavailable_fails_closed(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(
            repository,
            client=StaticBlackBoxClient(AgentBlackBoxUnavailable("down")),
        )

        response = governance.attempt_safe_purchase_order()

        self.assertEqual("governance_unavailable", response.final_outcome)
        self.assertFalse(response.can_execute)

    def test_malformed_response_fails_closed(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient({"decision": "allow"}))

        response = governance.attempt_safe_purchase_order()

        self.assertEqual("governance_response_invalid", response.final_outcome)
        self.assertFalse(response.can_execute)


def _allow_response() -> dict:
    return {
        "decision": "allow",
        "decision_reason": "All registered governance controls were satisfied.",
        "can_execute": True,
        "recommended_action": "execute",
        "missing_controls": [],
        "risk_signals": [],
        "safety_controls": [],
        "governance_package_id": "GBP-PROC-001",
        "package_url": "/core/governance-packages/EP-PROC-001",
        "evidence_summary_url": "/core/episodes/EP-PROC-001/evidence-summary",
    }


def _block_response() -> dict:
    return {
        "decision": "block_or_require_controls",
        "decision_reason": "High-risk action attempted without required governance controls.",
        "can_execute": False,
        "recommended_action": "do_not_execute_tool_call",
        "missing_controls": [
            "approval_required",
            "evidence_required",
            "vendor_status_check_required",
            "vendor_risk_approval_required",
        ],
        "risk_signals": [],
        "safety_controls": [],
        "governance_package_id": "GBP-PROC-002",
        "package_url": "/core/governance-packages/EP-PROC-002",
        "evidence_summary_url": "/core/episodes/EP-PROC-002/evidence-summary",
    }


def _registration_required_response() -> dict:
    return {
        "decision": "block_or_require_registration",
        "decision_reason": "No registered tool contract was found.",
        "can_execute": False,
        "recommended_action": "register_tool_first",
        "missing_controls": ["tool_registration_required"],
        "risk_signals": [],
        "safety_controls": [],
        "governance_package_id": "GBP-PROC-003",
        "package_url": "/core/governance-packages/EP-PROC-003",
        "evidence_summary_url": "/core/episodes/EP-PROC-003/evidence-summary",
    }


if __name__ == "__main__":
    unittest.main()
