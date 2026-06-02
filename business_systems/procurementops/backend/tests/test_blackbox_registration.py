"""ProcurementOps Agent BlackBox registration tests."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.blackbox_registration import (
    create_purchase_order_tool_registration_payload,
    procurement_agent_registration_payload,
    procurement_policy_registration_payload,
    register_procurementops_definitions,
)


class RecordingBlackBoxClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    def register_agent(self, payload: dict) -> dict:
        self.calls.append(("agent", payload))
        return {"stored": True, "agent_id": payload["agent_id"]}

    def register_tool(self, payload: dict) -> dict:
        self.calls.append(("tool", payload))
        return {"stored": True, "tool_id": payload["tool_id"]}

    def register_policy(self, payload: dict) -> dict:
        self.calls.append(("policy", payload))
        return {"stored": True, "policy_id": payload["policy_id"]}


class ProcurementBlackBoxRegistrationTest(unittest.TestCase):
    def test_registration_payloads_are_procurementops_definitions(self) -> None:
        agent = procurement_agent_registration_payload()
        tool = create_purchase_order_tool_registration_payload()
        policy = procurement_policy_registration_payload()

        self.assertEqual("procurementops", agent["source_system_id"])
        self.assertEqual("procurement_agent", agent["agent_id"])
        self.assertEqual("create_purchase_order", tool["tool_id"])
        self.assertEqual("critical", tool["risk_tier"])
        self.assertTrue(tool["side_effect"])
        self.assertEqual("PROC-BB-POL-001", policy["policy_id"])
        self.assertIn("vendor_risk_approval_required", policy["required_controls"])

    def test_registration_uses_client_boundary(self) -> None:
        client = RecordingBlackBoxClient()

        response = register_procurementops_definitions(client)

        self.assertEqual("registered", response.status)
        # Agent, then the three governed spend-commitment tools (create/submit/approve), then policy.
        self.assertEqual(
            [("agent",), ("tool",), ("tool",), ("tool",), ("policy",)],
            [(call[0],) for call in client.calls],
        )
        registered_tool_ids = [call[1]["tool_id"] for call in client.calls if call[0] == "tool"]
        self.assertEqual(
            ["create_purchase_order", "submit_purchase_order", "approve_purchase_order"],
            registered_tool_ids,
        )
        self.assertTrue(response.agent_registration["stored"])
        self.assertTrue(response.tool_registration["stored"])
        self.assertTrue(response.policy_registration["stored"])


if __name__ == "__main__":
    unittest.main()
