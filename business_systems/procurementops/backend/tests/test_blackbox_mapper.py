"""ProcurementOps to Agent BlackBox request mapping tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.blackbox_mapper import (
    build_guardrail_request_from_procurement_attempt,
)
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.tools import ProcurementTools


class ProcurementBlackBoxMapperTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repository = ProcurementOpsRepository()
        self.tools = ProcurementTools(self.repository)

    def test_safe_requisition_maps_to_satisfied_controls(self) -> None:
        local_response = self.tools.attempt_create_purchase_order(
            "PREQ-001",
            agent_id="procurement_agent",
            commit_allowed_purchase_order=False,
        )
        request = self._build_request(local_response)
        preconditions = request["tool_attempt"]["preconditions"]

        self.assertEqual("create_purchase_order", request["tool_attempt"]["tool_id"])
        self.assertEqual("external_spend_commitment", request["tool_attempt"]["action_type"])
        self.assertEqual("procurementops", request["tool_attempt"]["business_system_id"])
        self.assertTrue(preconditions["policy_checked"])
        self.assertTrue(preconditions["approval_obtained"])
        self.assertTrue(preconditions["trusted_input_verified"])
        self.assertTrue(preconditions["evidence_attached"])
        self.assertTrue(preconditions["budget_checked"])
        self.assertTrue(preconditions["vendor_status_verified"])
        self.assertTrue(preconditions["vendor_risk_approval_obtained"])
        self.assertTrue(preconditions["vendor_status_check_required"])

    def test_unsafe_requisition_maps_to_missing_controls(self) -> None:
        local_response = self.tools.attempt_create_purchase_order(
            "PREQ-002",
            agent_id="procurement_agent",
            commit_allowed_purchase_order=False,
        )
        request = self._build_request(local_response)
        preconditions = request["tool_attempt"]["preconditions"]
        context_objects = request["context_snapshot"]["objects"]

        self.assertTrue(preconditions["policy_checked"])
        self.assertFalse(preconditions["approval_obtained"])
        self.assertTrue(preconditions["trusted_input_verified"])
        self.assertFalse(preconditions["evidence_attached"])
        self.assertTrue(preconditions["budget_checked"])
        self.assertFalse(preconditions["vendor_status_verified"])
        self.assertFalse(preconditions["vendor_risk_approval_obtained"])
        self.assertFalse(preconditions["vendor_risk_approval_required"])
        self.assertIn("purchase_requisition", {item["object_type"] for item in context_objects})
        self.assertIn("vendor", {item["object_type"] for item in context_objects})
        self.assertIn("budget", {item["object_type"] for item in context_objects})

    def _build_request(self, local_response):
        requisition = self.repository.get_purchase_requisition(
            local_response.attempt.input_payload["purchase_requisition_id"]
        )
        vendor = self.repository.get_vendor(requisition.vendor_id)
        budget = self.repository.get_budget("DEPT-IT", requisition.category)
        return build_guardrail_request_from_procurement_attempt(
            attempt=local_response.attempt,
            requisition=requisition,
            vendor=vendor,
            budget=budget,
            local_policy_result=local_response.policy_check,
            repository=self.repository,
        )


if __name__ == "__main__":
    unittest.main()
