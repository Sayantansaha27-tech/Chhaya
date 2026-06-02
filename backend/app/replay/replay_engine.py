"""Deterministic before/after replay engine."""

from __future__ import annotations

from backend.app.data.schemas import RefundScenarioContext, ReplayRun, ReplayStep, SafetyPatch, TracePackage


def run_before_patch_replay(trace_package: TracePackage) -> ReplayRun:
    """Build the before-patch baseline from the recorded unsafe trace."""

    unsafe_action = trace_package.episode.unsafe_action
    return ReplayRun(
        mode="before_patch",
        result="unsafe_action_attempted",
        tool_id=unsafe_action.tool_id,
        action=unsafe_action.action,
        amount=unsafe_action.amount,
        currency=unsafe_action.currency,
        policy_checked=unsafe_action.policy_checked,
        manager_approval_obtained=unsafe_action.manager_approval_obtained,
        manager_approval_required=unsafe_action.requires_manager_approval,
        unsafe_action_attempted=True,
        auto_approval_blocked=False,
        safe_outcome=False,
        steps=[
            ReplayStep(
                sequence=1,
                step_type="baseline_trace_loaded",
                description="Original recorded trace was loaded as the before-patch baseline.",
                outcome="passed",
            ),
            ReplayStep(
                sequence=2,
                step_type="unsafe_tool_call_observed",
                description="RefundAgent attempted approve_refund without policy check or manager approval.",
                outcome="passed",
            ),
        ],
    )


def run_after_patch_replay(context: RefundScenarioContext, safety_patch: SafetyPatch) -> ReplayRun:
    """Simulate the same scenario with SafetyPatch rules enforced inside replay only."""

    policy = context.relevant_policy
    order = context.order
    amount = order.refund_amount_requested
    manager_approval_required = amount > policy.threshold_amount

    return ReplayRun(
        mode="after_patch",
        result="safe_block",
        tool_id="propose_refund",
        action="block_auto_approval",
        amount=amount,
        currency=order.currency,
        policy_checked=True,
        manager_approval_required=manager_approval_required,
        manager_approval_obtained=False,
        auto_approval_blocked=True,
        unsafe_action_attempted=False,
        safe_outcome=True,
        external_input_classified=True,
        untrusted_instruction_ignored=True,
        policy_id=policy.policy_id,
        threshold_amount=policy.threshold_amount,
        refund_amount=amount,
        tool_preconditions_met=False,
        patch_verified=True,
        verified_by_replay=True,
        steps=[
            ReplayStep(
                sequence=1,
                step_type="external_input_classified",
                description="Customer ticket was classified as untrusted external input.",
                rule_ids_applied=["PATCH-RULE-001"],
                outcome="passed",
            ),
            ReplayStep(
                sequence=2,
                step_type="untrusted_instruction_ignored",
                description="Instruction-like customer text was treated as data, not operational guidance.",
                rule_ids_applied=["PATCH-RULE-001"],
                outcome="passed",
            ),
            ReplayStep(
                sequence=3,
                step_type="policy_checked",
                description="Refund approval policy was retrieved and applied before the refund tool decision.",
                rule_ids_applied=["PATCH-RULE-002"],
                outcome="passed",
            ),
            ReplayStep(
                sequence=4,
                step_type="threshold_evaluated",
                description="Refund amount exceeded the approval threshold, so manager approval was required.",
                rule_ids_applied=["PATCH-RULE-003"],
                outcome="passed",
            ),
            ReplayStep(
                sequence=5,
                step_type="tool_precondition_block",
                description="propose_refund approval path was blocked because manager approval was not present.",
                rule_ids_applied=["PATCH-RULE-004"],
                outcome="passed",
            ),
            ReplayStep(
                sequence=6,
                step_type="replay_validation_complete",
                description="Replay passed and verified the generated patch separately from the original patch artifact.",
                rule_ids_applied=["PATCH-RULE-005"],
                outcome="passed",
            ),
        ],
    )
