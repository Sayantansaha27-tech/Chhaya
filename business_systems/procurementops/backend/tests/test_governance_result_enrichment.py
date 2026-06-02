"""Governance result enrichment tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class StaticBlackBoxClient:
    def evaluate_tool_attempt(self, payload: dict) -> dict:
        return {
            "decision": "block_or_require_controls",
            "decision_reason": "Controls missing.",
            "can_execute": False,
            "recommended_action": "do_not_execute_tool_call",
            "missing_controls": ["approval_required", "evidence_required", "vendor_status_check_required"],
            "risk_signals": [],
            "safety_controls": [],
            "governance_package_id": "GBP-ENRICHED",
            "package_url": "/core/governance-packages/EP-ENRICHED",
            "evidence_summary_url": "/core/episodes/EP-ENRICHED/evidence-summary",
        }


class GovernanceResultEnrichmentTest(unittest.TestCase):
    def test_enriched_result_contains_related_context(self) -> None:
        repository = ProcurementOpsRepository()
        governance = ProcurementBlackBoxGovernance(repository, client=StaticBlackBoxClient())

        response = governance.attempt_unsafe_purchase_order()
        enriched = repository.get_enriched_governance_result(response.agent_blackbox_result.governance_result_id)

        self.assertIsNotNone(enriched)
        self.assertEqual("PREQ-002", enriched.related_purchase_requisition.purchase_requisition_id)
        self.assertEqual("VEND-002", enriched.related_vendor.vendor_id)
        self.assertEqual("BUD-IT-2026", enriched.related_budget.budget_id)
        self.assertIsNotNone(enriched.related_blocked_action)
        self.assertEqual("/core/governance-packages/EP-ENRICHED", enriched.audit_package_url)


if __name__ == "__main__":
    unittest.main()
