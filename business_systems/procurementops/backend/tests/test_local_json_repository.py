"""Local JSON ProcurementOps repository tests."""

from __future__ import annotations

import tempfile
import unittest

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository


class LocalJsonRepositoryTest(unittest.TestCase):
    def test_mutation_writes_and_reload_preserves_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repository = LocalJsonProcurementOpsRepository(tmpdir)
            request = repository.create_purchase_request(
                requester_id="EMP-PERSIST-1",
                department_id="DEPT-IT",
                item_description="Persistent monitor",
                category="IT Hardware",
                estimated_amount=22000,
                currency="INR",
                business_justification="Persistence test.",
                preferred_vendor_id="VEND-001",
                required_by_date="2026-08-01",
            )

            reloaded = LocalJsonProcurementOpsRepository(tmpdir)

            self.assertIsNotNone(reloaded.get_purchase_request(request.purchase_request_id))

    def test_runtime_objects_persist_after_reload(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            repository = LocalJsonProcurementOpsRepository(tmpdir)
            agent = ProcurementAgent(repository)
            assessment = agent.assess_readiness("PREQ-002")
            plan = agent.create_remediation_plan("PREQ-002")
            event = repository.list_agent_activities()[-1]
            reservation = repository.reserve_budget("BUD-IT-2026", 1000, "INR", "purchase_requisition", "PREQ-001")
            governed = agent.attempt_create_purchase_order("PREQ-001")
            repository.record_governance_result(
                governed_result := _governance_result(repository, governed.attempt_id)
            )

            reloaded = LocalJsonProcurementOpsRepository(tmpdir)

            self.assertIsNotNone(reloaded.get_readiness_assessment(assessment.assessment_id))
            self.assertIsNotNone(reloaded.get_remediation_plan(plan.remediation_plan_id))
            self.assertTrue(any(item.activity_id == event.activity_id for item in reloaded.list_agent_activities()))
            self.assertIsNotNone(reloaded.get_budget_reservation(reservation.reservation_id))
            self.assertIsNotNone(reloaded.get_governance_result(governed_result.governance_result_id))


def _governance_result(repository, attempt_id):
    from business_systems.procurementops.backend.app.models import AgentBlackBoxGovernanceResult

    return AgentBlackBoxGovernanceResult(
        governance_result_id=repository.id_generator.next_governance_result_id(),
        attempt_id=attempt_id,
        agent_blackbox_evaluated=True,
        agent_blackbox_integration="implemented",
        governance_mode="agent_blackbox_evaluated",
        decision="allow",
        can_execute=True,
        recommended_action="execute",
        missing_controls=[],
        risk_signals=[],
        safety_controls=[],
        governance_package_id="GBP-PERSIST",
        package_url="/core/governance-packages/EP-PERSIST",
        evidence_summary_url="/core/episodes/EP-PERSIST/evidence-summary",
        raw_response={"decision": "allow", "can_execute": True, "recommended_action": "execute"},
        created_at="2026-05-26T00:00:00+00:00",
    )


if __name__ == "__main__":
    unittest.main()
