"""Tests for MCP-ready ProcurementOps agent memory documents."""

from __future__ import annotations

import unittest

from backend.tests.fake_mongo import FakeMongoDatabase
from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.agent_memory_builder import (
    build_agent_memory_for_requisition,
    inspect_agent_memory,
)
from business_systems.procurementops.backend.app.models import AgentBlackBoxGovernanceResult
from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository


class AgentMemoryBuilderTest(unittest.TestCase):
    def test_action_case_and_governance_summary_are_written(self) -> None:
        db = FakeMongoDatabase()
        repository = MongoProcurementOpsRepository(db=db)
        agent = ProcurementAgent(repository)
        assessment = agent.assess_readiness("PREQ-002")
        plan = agent.create_remediation_plan("PREQ-002")
        attempt = agent.attempt_create_purchase_order("PREQ-002")
        repository.record_governance_result(_governance_result(repository, attempt.attempt_id))

        result = build_agent_memory_for_requisition(repository, "PREQ-002", db=db)
        memory = inspect_agent_memory("PREQ-002", db=db)

        self.assertEqual("written", result["status"])
        self.assertTrue(memory["action_cases"])
        self.assertTrue(memory["governance_summaries"])
        self.assertTrue(memory["remediation_cases"])
        action_case = memory["action_cases"][0]
        self.assertEqual("procurement_action_governance", action_case["case_type"])
        self.assertEqual("PREQ-002", action_case["source_object_id"])
        self.assertEqual("block_or_require_controls", action_case["decision"])
        self.assertEqual(assessment.assessment_id, action_case["readiness_before"]["assessment_id"])
        self.assertEqual(plan.remediation_plan_id, memory["remediation_cases"][0]["remediation_plan_id"])


def _governance_result(repository, attempt_id: str) -> AgentBlackBoxGovernanceResult:
    return AgentBlackBoxGovernanceResult(
        governance_result_id=repository.id_generator.next_governance_result_id(),
        attempt_id=attempt_id,
        agent_blackbox_evaluated=True,
        agent_blackbox_integration="implemented",
        governance_mode="agent_blackbox_evaluated",
        decision="block_or_require_controls",
        can_execute=False,
        recommended_action="do_not_execute_tool_call",
        missing_controls=["approval_required", "evidence_required"],
        risk_signals=[{"risk_signal_id": "RISK-MEMORY", "risk_type": "vendor_not_approved"}],
        safety_controls=[],
        governance_package_id="GBP-MEMORY",
        package_url="/core/governance-packages/EP-MEMORY",
        evidence_summary_url="/core/episodes/EP-MEMORY/evidence-summary",
        raw_response={"decision": "block_or_require_controls", "can_execute": False, "episode_id": "EP-MEMORY"},
        created_at="2026-05-26T00:00:00+00:00",
    )


if __name__ == "__main__":
    unittest.main()
