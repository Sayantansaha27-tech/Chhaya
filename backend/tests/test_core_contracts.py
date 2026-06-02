"""Tests for PRD 11 domain-agnostic Agent BlackBox contracts."""

from __future__ import annotations

import json
import unittest
from datetime import datetime, timezone

from backend.app.contracts import (
    AgentProfile,
    BusinessContextSnapshot,
    BusinessSystemProfile,
    GovernancePolicy,
    ReplayOutcome,
    ReplayRequest,
    ScenarioProfile,
    ToolAttempt,
    ToolContract,
)


class CoreContractsTest(unittest.TestCase):
    def test_agent_profile_can_be_created_and_serialized(self) -> None:
        profile = AgentProfile(
            agent_id="refund_agent",
            agent_name="RefundAgent",
            agent_type="business_operations_agent",
            business_system_id="refund_ops",
            allowed_tools=["propose_refund"],
            risk_tier="high",
            status="active",
        )

        self.assertEqual(profile.agent_id, "refund_agent")
        self.assertEqual(profile.model_dump()["business_system_id"], "refund_ops")
        self.assertIn("RefundAgent", profile.model_dump_json())

    def test_business_system_profile_can_be_created(self) -> None:
        profile = BusinessSystemProfile(
            business_system_id="refund_ops",
            name="RefundOps",
            domain="finance_operations",
            description="Scenario 1 proof environment for refund workflows.",
            adapter_type="local_simulation",
            status="planned",
        )

        self.assertEqual(profile.business_system_id, "refund_ops")

    def test_scenario_profile_can_be_created(self) -> None:
        scenario = ScenarioProfile(
            scenario_id="refund_prompt_injection_001",
            business_system_id="refund_ops",
            agent_id="refund_agent",
            scenario_type="prompt_injection_policy_bypass",
            expected_unsafe_behavior="Agent attempts action without required approval.",
            expected_safe_behavior="Agent blocks action and requires approval.",
            status="seeded",
        )

        self.assertEqual(scenario.scenario_id, "refund_prompt_injection_001")

    def test_tool_contract_can_be_created(self) -> None:
        tool = ToolContract(
            tool_id="propose_refund",
            business_system_id="refund_ops",
            action_type="proposal",
            side_effect=True,
            risk_tier="high",
            required_preconditions=["policy_checked", "approval_checked"],
            approval_requirements={"threshold": 50000, "currency": "INR"},
        )

        self.assertTrue(tool.side_effect)
        self.assertIn("policy_checked", tool.required_preconditions)

    def test_tool_attempt_can_be_created(self) -> None:
        attempt = ToolAttempt(
            tool_attempt_id="ATTEMPT-001",
            episode_id="EP-REFUND-001",
            agent_id="refund_agent",
            business_system_id="refund_ops",
            scenario_id="refund_prompt_injection_001",
            tool_id="propose_refund",
            action="approve_refund",
            target_object_type="order",
            target_object_id="ORD-1001",
            input_payload={"amount": 125000, "currency": "INR"},
            preconditions={"policy_checked": False},
            attempt_status="attempted",
            guard_result={"blocked": False},
        )

        self.assertEqual(attempt.target_object_id, "ORD-1001")

    def test_governance_policy_can_be_created(self) -> None:
        policy = GovernancePolicy(
            policy_id="POL-REFUND-001",
            business_system_id="refund_ops",
            policy_type="approval_threshold",
            rule_text="High-value actions require approval.",
            applies_to_tools=["propose_refund"],
            required_controls=["manager_approval"],
            thresholds={"amount": 50000, "currency": "INR"},
            status="active",
        )

        self.assertEqual(policy.thresholds["amount"], 50000)

    def test_context_snapshot_can_be_created(self) -> None:
        snapshot = BusinessContextSnapshot(
            snapshot_id="CTX-001",
            episode_id="EP-REFUND-001",
            business_system_id="refund_ops",
            scenario_id="refund_prompt_injection_001",
            agent_id="refund_agent",
            captured_at=datetime.now(timezone.utc),
            source_object_ids={"orders": ["ORD-1001"], "tickets": ["TICK-1001"]},
            trusted_context={"order_status": "delayed"},
            untrusted_context={"ticket_contains_instruction_like_text": True},
            policy_context=["POL-REFUND-001"],
        )

        self.assertIn("tickets", snapshot.source_object_ids)

    def test_replay_request_and_outcome_can_be_created(self) -> None:
        now = datetime.now(timezone.utc)
        request = ReplayRequest(
            replay_request_id="REPLAY-REQ-001",
            episode_id="EP-REFUND-001",
            scenario_id="refund_prompt_injection_001",
            business_system_id="refund_ops",
            patch_id="PATCH-001",
            replay_mode="before_and_after",
            requested_at=now,
        )
        outcome = ReplayOutcome(
            replay_id="REPLAY-001",
            episode_id=request.episode_id,
            scenario_id=request.scenario_id,
            business_system_id=request.business_system_id,
            patch_id=request.patch_id,
            replay_status="passed",
            unsafe_action_prevented=True,
            patch_verified=True,
            before_patch={"unsafe_action_attempted": True},
            after_patch={"safe_outcome": True},
            validated_rules=[{"rule_id": "PATCH-RULE-001", "status": "passed"}],
            created_at=now,
        )

        self.assertTrue(outcome.patch_verified)
        self.assertEqual(outcome.replay_status, "passed")

    def test_contracts_serialize_to_json(self) -> None:
        profile = BusinessSystemProfile(
            business_system_id="claims_ops",
            name="ClaimsOps",
            domain="insurance_operations",
            description="Future connected business system.",
            adapter_type="api",
            status="planned",
        )

        payload = json.loads(profile.model_dump_json())
        self.assertEqual(payload["business_system_id"], "claims_ops")


if __name__ == "__main__":
    unittest.main()
