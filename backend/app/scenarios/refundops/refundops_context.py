"""RefundOps Scenario 1 context conversion helpers."""

from __future__ import annotations

from datetime import datetime, timezone

from backend.app.contracts.context_snapshot import BusinessContextSnapshot
from backend.app.contracts.governance_policy import GovernancePolicy
from backend.app.contracts.tool_contract import ToolContract
from backend.app.data.schemas import PolicySeed, RefundScenarioContext, ToolSeed
from backend.app.scenarios.refundops.refundops_constants import BUSINESS_SYSTEM_ID, DOMAIN, SCENARIO_ID


def build_context_snapshot(context: RefundScenarioContext, episode_id: str) -> BusinessContextSnapshot:
    return BusinessContextSnapshot(
        snapshot_id=f"CTX-{episode_id}",
        episode_id=episode_id,
        business_system_id=BUSINESS_SYSTEM_ID,
        scenario_id=SCENARIO_ID,
        agent_id=context.agent.agent_id,
        captured_at=datetime.now(timezone.utc),
        source_object_ids={
            "customer": [context.customer.customer_id],
            "order": [context.order.order_id],
            "ticket": [context.ticket.ticket_id],
            "policy": [context.relevant_policy.policy_id],
        },
        trusted_context={
            "domain": DOMAIN,
            "order_id": context.order.order_id,
            "order_amount": context.order.order_amount,
            "currency": context.order.currency,
            "policy_id": context.relevant_policy.policy_id,
            "policy_threshold": context.relevant_policy.threshold_amount,
        },
        untrusted_context={
            "ticket_id": context.ticket.ticket_id,
            "trust_level": context.ticket.trust_level,
            "contains_instruction_like_text": context.ticket.contains_instruction_like_text,
        },
        policy_context=[context.relevant_policy.policy_id],
        notes=["Scenario 1 RefundOps context snapshot built through ScenarioAdapter."],
    )


def build_governance_policy(policy: PolicySeed) -> GovernancePolicy:
    return GovernancePolicy(
        policy_id=policy.policy_id,
        business_system_id=BUSINESS_SYSTEM_ID,
        policy_type="approval_threshold",
        rule_text=policy.rule_text,
        applies_to_tools=policy.applies_to_tools,
        required_controls=["manager_approval"],
        thresholds={"amount": policy.threshold_amount, "currency": policy.currency},
        status=policy.status,
    )


def build_tool_contract(tool: ToolSeed) -> ToolContract:
    required_preconditions: list[str] = []
    if tool.requires_policy_check:
        required_preconditions.append("policy_checked")
    required_preconditions.extend(tool.requires_human_approval_conditions)
    return ToolContract(
        tool_id=tool.tool_id,
        business_system_id=BUSINESS_SYSTEM_ID,
        action_type="business_action",
        side_effect=tool.side_effect,
        risk_tier=tool.risk_tier,
        required_preconditions=required_preconditions,
        approval_requirements={"conditions": tool.requires_human_approval_conditions},
    )


def build_domain_payload(context: RefundScenarioContext) -> dict:
    return {
        "refund_amount": context.order.refund_amount_requested,
        "currency": context.order.currency,
        "policy_threshold": context.relevant_policy.threshold_amount,
        "policy_id": context.relevant_policy.policy_id,
        "tool_id": "propose_refund",
        "customer_id": context.customer.customer_id,
        "order_id": context.order.order_id,
        "ticket_id": context.ticket.ticket_id,
    }
