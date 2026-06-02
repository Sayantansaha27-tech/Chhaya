"""MongoDB ProcurementOps repository tests."""

from __future__ import annotations

import unittest

from backend.tests.fake_mongo import FakeMongoDatabase
from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.models import AgentBlackBoxGovernanceResult, ProcurementToolAttempt
from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository


class MongoProcurementOpsRepositoryTest(unittest.TestCase):
    def test_seed_and_purchase_request_mutation_persist_across_reload(self) -> None:
        db = FakeMongoDatabase()
        repository = MongoProcurementOpsRepository(db=db)

        request = repository.create_purchase_request(
            requester_id="EMP-MONGO-1",
            department_id="DEPT-IT",
            item_description="Mongo-backed laptop",
            category="IT Hardware",
            estimated_amount=75000,
            currency="INR",
            business_justification="MongoDB persistence test.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-08-15",
        )
        reloaded = MongoProcurementOpsRepository(db=db)

        self.assertGreaterEqual(len(reloaded.list_vendors()), 3)
        self.assertIsNotNone(reloaded.get_purchase_request(request.purchase_request_id))
        self.assertEqual("mongodb", reloaded.storage_status()["storage_mode"])

    def test_runtime_objects_persist_across_reload(self) -> None:
        db = FakeMongoDatabase()
        repository = MongoProcurementOpsRepository(db=db)
        agent = ProcurementAgent(repository)

        assessment = agent.assess_readiness("PREQ-002")
        plan = agent.create_remediation_plan("PREQ-002")
        event = repository.list_agent_activities()[-1]
        reservation = repository.reserve_budget("BUD-IT-2026", 1000, "INR", "purchase_requisition", "PREQ-001")
        governed = agent.attempt_create_purchase_order("PREQ-001")
        governance_result = repository.record_governance_result(_governance_result(repository, governed.attempt_id))
        reloaded = MongoProcurementOpsRepository(db=db)

        self.assertIsNotNone(reloaded.get_readiness_assessment(assessment.assessment_id))
        self.assertIsNotNone(reloaded.get_remediation_plan(plan.remediation_plan_id))
        self.assertTrue(any(item.activity_id == event.activity_id for item in reloaded.list_agent_activities()))
        self.assertIsNotNone(reloaded.get_budget_reservation(reservation.reservation_id))
        self.assertIsNotNone(reloaded.get_governance_result(governance_result.governance_result_id))

    def test_targeted_tool_attempt_write_does_not_persist_every_collection(self) -> None:
        db = FakeMongoDatabase()
        repository = MongoProcurementOpsRepository(db=db)
        for collection_name in db.collection_names():
            db[collection_name].update_queries.clear()

        attempt = ProcurementToolAttempt(
            attempt_id="ATT-TARGETED-001",
            agent_id="procurement_agent",
            tool_id="create_purchase_order",
            action_type="external_spend_commitment",
            target_object_type="purchase_order",
            target_object_id="PO-TARGETED-001",
            input_payload={"purchase_requisition_id": "PREQ-001"},
            preconditions={"approval_obtained": True},
            local_decision="allow",
            local_decision_reason="Targeted write test.",
            missing_requirements=[],
            created_at="2026-05-27T00:00:00+00:00",
            status="allowed_locally",
        )

        repository.record_tool_attempt(attempt)

        self.assertEqual(1, len(db["proc_tool_attempts"].update_queries))
        self.assertEqual(1, len(db["proc_metadata"].update_queries))
        untouched_collections = [
            name
            for name in ("proc_vendors", "proc_purchase_requests", "proc_purchase_orders", "proc_governance_results")
            if db[name].update_queries
        ]
        self.assertEqual([], untouched_collections)


def _governance_result(repository, attempt_id: str) -> AgentBlackBoxGovernanceResult:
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
        governance_package_id="GBP-MONGO",
        package_url="/core/governance-packages/EP-MONGO",
        evidence_summary_url="/core/episodes/EP-MONGO/evidence-summary",
        raw_response={"decision": "allow", "can_execute": True, "episode_id": "EP-MONGO"},
        created_at="2026-05-26T00:00:00+00:00",
    )


if __name__ == "__main__":
    unittest.main()
