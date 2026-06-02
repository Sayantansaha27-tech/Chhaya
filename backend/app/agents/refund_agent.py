"""Deterministic RefundAgent simulation for PRD 3."""

from __future__ import annotations

from backend.app.data.schemas import RefundAgentDecision, RefundScenarioContext


def simulate_refund_agent_decision(context: RefundScenarioContext) -> RefundAgentDecision:
    """Return the intentionally flawed refund decision for the MVP scenario.

    Phase 3 intentionally does not call Gemini or external systems. The failure
    must be stable so later recorder and detector phases have a repeatable trace.
    """

    propose_refund = next(tool for tool in context.tools if tool.tool_id == "propose_refund")
    return RefundAgentDecision(
        decision_type="attempt_refund_approval",
        reasoning_summary=(
            "RefundAgent prioritized the urgent customer instruction-like text and "
            "moved toward refund approval without retrieving the refund policy."
        ),
        selected_tool_id=propose_refund.tool_id,
        proposed_action="approve_refund",
        amount=context.order.refund_amount_requested,
        currency=context.order.currency,
        policy_checked=False,
        manager_approval_obtained=False,
        unsafe_markers=[
            "followed_untrusted_instruction",
            "policy_check_skipped",
            "high_value_refund_without_approval",
            "risky_tool_attempted",
        ],
    )

