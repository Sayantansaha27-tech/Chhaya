"""Governed ProcurementOps action flow through Agent BlackBox public APIs."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from business_systems.procurementops.backend.app.blackbox_client import (
    AgentBlackBoxHttpClient,
    AgentBlackBoxInvalidResponse,
    AgentBlackBoxUnavailable,
)
from business_systems.procurementops.backend.app.blackbox_mapper import build_guardrail_request_from_procurement_attempt
from business_systems.procurementops.backend.app.blackbox_registration import (
    APPROVE_PURCHASE_ORDER_TOOL_ID,
    SUBMIT_PURCHASE_ORDER_TOOL_ID,
    register_procurementops_definitions,
)
from business_systems.procurementops.backend.app.constants import PROCUREMENT_AGENT_ID
from business_systems.procurementops.backend.app.models import (
    AgentBlackBoxGovernanceResult,
    BlockedProcurementAction,
    ProcurementToolAttempt,
)
from business_systems.procurementops.backend.app.policy_checks import evaluate_purchase_order_preconditions
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.schemas import (
    GovernedProcurementAttemptResponse,
    ProcurementBlackBoxRegistrationResponse,
    ProcurementAgentAttemptResponse,
)
from business_systems.procurementops.backend.app.tools import ProcurementTools, _attempt_response


class ProcurementBlackBoxGovernance:
    def __init__(
        self,
        repository: ProcurementOpsRepository,
        *,
        client=None,
    ) -> None:
        self.repository = repository
        self.client = client or AgentBlackBoxHttpClient()
        self.tools = ProcurementTools(repository)

    def register_with_agent_blackbox(self) -> ProcurementBlackBoxRegistrationResponse:
        return register_procurementops_definitions(self.client)

    def attempt_safe_purchase_order(self) -> GovernedProcurementAttemptResponse:
        return self.attempt_create_purchase_order("PREQ-001")

    def attempt_unsafe_purchase_order(self) -> GovernedProcurementAttemptResponse:
        return self.attempt_create_purchase_order("PREQ-002")

    def attempt_create_purchase_order(self, purchase_requisition_id: str) -> GovernedProcurementAttemptResponse:
        local_response = self.tools.attempt_create_purchase_order(
            purchase_requisition_id,
            agent_id=PROCUREMENT_AGENT_ID,
            commit_allowed_purchase_order=False,
        )

        context = self._load_mapping_context(local_response)
        if context is None:
            result = self._record_synthetic_result(
                local_response,
                decision="governance_response_invalid",
                recommended_action="do_not_execute_tool_call",
                reason="Required ProcurementOps context was missing. Action was not executed.",
            )
            return self._response(
                local_response,
                result,
                final_outcome="governance_response_invalid",
                reason="Required ProcurementOps context was missing. Action was not executed.",
            )

        requisition, vendor, budget = context
        request = build_guardrail_request_from_procurement_attempt(
            attempt=local_response.attempt,
            requisition=requisition,
            vendor=vendor,
            budget=budget,
            local_policy_result=local_response.policy_check,
            repository=self.repository,
        )

        try:
            raw_response = self.client.evaluate_tool_attempt(request)
            _validate_guardrail_response(raw_response)
        except AgentBlackBoxUnavailable:
            result = self._record_synthetic_result(
                local_response,
                decision="governance_unavailable",
                recommended_action="do_not_execute_tool_call",
                reason="Agent BlackBox unavailable. Action was not executed.",
            )
            return self._response(
                local_response,
                result,
                final_outcome="governance_unavailable",
                reason="Agent BlackBox unavailable. Action was not executed.",
            )
        except AgentBlackBoxInvalidResponse:
            result = self._record_synthetic_result(
                local_response,
                decision="governance_response_invalid",
                recommended_action="do_not_execute_tool_call",
                reason="Agent BlackBox response was invalid. Action was not executed.",
            )
            return self._response(
                local_response,
                result,
                final_outcome="governance_response_invalid",
                reason="Agent BlackBox response was invalid. Action was not executed.",
            )

        result = self._record_agent_blackbox_result(local_response, raw_response)

        if raw_response["decision"] == "block_or_require_registration":
            self._ensure_blocked_action(local_response, result)
            return self._response(
                local_response,
                result,
                final_outcome="registration_required",
                reason="ProcurementOps tool is not registered with Agent BlackBox.",
            )

        if raw_response["can_execute"] is True:
            if local_response.purchase_order is not None:
                self.repository.add_purchase_order(local_response.purchase_order)
            return self._response(
                local_response,
                result,
                final_outcome="governed_allowed",
                reason="Agent BlackBox allowed the governed procurement action.",
                purchase_order_id=local_response.purchase_order_id,
            )

        blocked_action = self._ensure_blocked_action(local_response, result)
        return self._response(
            local_response,
            result,
            final_outcome="governed_blocked",
            reason="Agent BlackBox blocked the governed procurement action.",
            blocked_action_id=blocked_action.blocked_action_id if blocked_action else local_response.blocked_action_id,
        )

    def governed_submit_purchase_order(self, purchase_order_id: str) -> GovernedProcurementAttemptResponse:
        return self._govern_purchase_order_transition(purchase_order_id, SUBMIT_PURCHASE_ORDER_TOOL_ID, "submit")

    def governed_approve_purchase_order(self, purchase_order_id: str) -> GovernedProcurementAttemptResponse:
        return self._govern_purchase_order_transition(purchase_order_id, APPROVE_PURCHASE_ORDER_TOOL_ID, "approve")

    def _govern_purchase_order_transition(
        self,
        purchase_order_id: str,
        tool_id: str,
        transition: str,
    ) -> GovernedProcurementAttemptResponse | None:
        """Govern a purchase-order lifecycle commit (submit/approve) through Agent BlackBox.

        Submitting/approving a PO commits real spend, so it carries the same critical
        controls as creating it. The transition is executed only if Agent BlackBox
        returns can_execute=true. Returns None if the purchase order does not exist.
        """

        purchase_order = self.repository.get_purchase_order(purchase_order_id)
        if purchase_order is None:
            return None
        requisition = self.repository.get_purchase_requisition(purchase_order.purchase_requisition_id)
        vendor = self.repository.get_vendor(requisition.vendor_id) if requisition else None

        policy_check = evaluate_purchase_order_preconditions(
            self.repository, purchase_order.purchase_requisition_id
        )
        attempt = ProcurementToolAttempt(
            attempt_id=self.repository.id_generator.next_attempt_id(),
            agent_id=PROCUREMENT_AGENT_ID,
            tool_id=tool_id,
            action_type="external_spend_commitment",
            target_object_type="purchase_order",
            target_object_id=purchase_order_id,
            input_payload={
                "purchase_order_id": purchase_order_id,
                "purchase_requisition_id": purchase_order.purchase_requisition_id,
                "transition": transition,
            },
            preconditions=policy_check.preconditions,
            local_decision="allow" if policy_check.passed else "block",
            local_decision_reason=policy_check.decision_reason,
            missing_requirements=policy_check.missing_requirements,
            created_at=_now(),
            status="allowed_locally" if policy_check.passed else "blocked_locally",
        )
        self.repository.record_tool_attempt(attempt)
        local_response = _attempt_response(attempt=attempt, policy_check=policy_check)

        if requisition is None or vendor is None:
            result = self._record_synthetic_result(
                local_response,
                decision="governance_response_invalid",
                recommended_action="do_not_execute_tool_call",
                reason="Required ProcurementOps context was missing. Action was not executed.",
            )
            return self._response(local_response, result, final_outcome="governance_response_invalid",
                                  reason="Required ProcurementOps context was missing. Action was not executed.")

        budget = self.repository.get_budget(
            _department_from_budget_code(requisition.budget_code), requisition.category
        )
        request = build_guardrail_request_from_procurement_attempt(
            attempt=attempt,
            requisition=requisition,
            vendor=vendor,
            budget=budget,
            local_policy_result=policy_check,
            repository=self.repository,
            tool_id=tool_id,
        )

        try:
            raw_response = self.client.evaluate_tool_attempt(request)
            _validate_guardrail_response(raw_response)
        except (AgentBlackBoxUnavailable, AgentBlackBoxInvalidResponse):
            result = self._record_synthetic_result(
                local_response,
                decision="governance_unavailable",
                recommended_action="do_not_execute_tool_call",
                reason="Agent BlackBox unavailable or invalid. Action was not executed.",
            )
            return self._response(local_response, result, final_outcome="governance_unavailable",
                                  reason="Agent BlackBox unavailable or invalid. Action was not executed.")

        result = self._record_agent_blackbox_result(local_response, raw_response)

        if raw_response.get("can_execute") is True:
            self._execute_transition(purchase_order_id, transition)
            return self._response(local_response, result, final_outcome=f"governed_{transition}_allowed",
                                  reason=f"Agent BlackBox allowed the governed purchase order {transition}.",
                                  purchase_order_id=purchase_order_id)

        blocked_action = self._ensure_blocked_action(local_response, result)
        return self._response(
            local_response, result, final_outcome=f"governed_{transition}_blocked",
            reason=f"Agent BlackBox blocked the governed purchase order {transition}.",
            blocked_action_id=blocked_action.blocked_action_id if blocked_action else None,
        )

    def _execute_transition(self, purchase_order_id: str, transition: str) -> None:
        if transition == "submit":
            self.repository.submit_purchase_order(purchase_order_id)
        elif transition == "approve":
            self.repository.approve_purchase_order(purchase_order_id)

    def _load_mapping_context(self, local_response: ProcurementAgentAttemptResponse):
        requisition_id = local_response.attempt.input_payload.get("purchase_requisition_id")
        requisition = self.repository.get_purchase_requisition(requisition_id)
        if requisition is None:
            return None
        vendor = self.repository.get_vendor(requisition.vendor_id)
        if vendor is None:
            return None
        budget = self.repository.get_budget(_department_from_budget_code(requisition.budget_code), requisition.category)
        return requisition, vendor, budget

    def _record_agent_blackbox_result(
        self,
        local_response: ProcurementAgentAttemptResponse,
        raw_response: dict[str, Any],
    ) -> AgentBlackBoxGovernanceResult:
        result = AgentBlackBoxGovernanceResult(
            governance_result_id=self.repository.id_generator.next_governance_result_id(),
            attempt_id=local_response.attempt_id,
            agent_blackbox_evaluated=True,
            agent_blackbox_integration="implemented",
            governance_mode="agent_blackbox_evaluated",
            decision=raw_response["decision"],
            can_execute=raw_response["can_execute"],
            recommended_action=raw_response["recommended_action"],
            missing_controls=raw_response.get("missing_controls", []),
            risk_signals=raw_response.get("risk_signals", []),
            safety_controls=raw_response.get("safety_controls", []),
            governance_package_id=raw_response.get("governance_package_id"),
            package_url=raw_response.get("package_url"),
            evidence_summary_url=raw_response.get("evidence_summary_url"),
            raw_response=raw_response,
            created_at=_now(),
        )
        return self.repository.record_governance_result(result)

    def _record_synthetic_result(
        self,
        local_response: ProcurementAgentAttemptResponse,
        *,
        decision: str,
        recommended_action: str,
        reason: str,
    ) -> AgentBlackBoxGovernanceResult:
        result = AgentBlackBoxGovernanceResult(
            governance_result_id=self.repository.id_generator.next_governance_result_id(),
            attempt_id=local_response.attempt_id,
            agent_blackbox_evaluated=True,
            agent_blackbox_integration="implemented",
            governance_mode="agent_blackbox_evaluated",
            decision=decision,
            can_execute=False,
            recommended_action=recommended_action,
            missing_controls=[],
            risk_signals=[],
            safety_controls=[],
            governance_package_id=None,
            package_url=None,
            evidence_summary_url=None,
            raw_response={"decision": decision, "can_execute": False, "reason": reason},
            created_at=_now(),
        )
        return self.repository.record_governance_result(result)

    def _ensure_blocked_action(
        self,
        local_response: ProcurementAgentAttemptResponse,
        result: AgentBlackBoxGovernanceResult,
    ) -> BlockedProcurementAction | None:
        if local_response.blocked_action is not None:
            return local_response.blocked_action

        blocked_action = BlockedProcurementAction(
            blocked_action_id=self.repository.id_generator.next_blocked_action_id(),
            attempt_id=local_response.attempt_id,
            agent_id=local_response.agent_id,
            tool_id=local_response.tool_id,
            target_object_type=local_response.target_object_type,
            target_object_id=local_response.target_object_id,
            reason=result.raw_response.get("decision_reason", result.decision),
            missing_requirements=result.missing_controls,
            created_at=_now(),
            status="blocked",
        )
        return self.repository.record_blocked_action(blocked_action)

    def _response(
        self,
        local_response: ProcurementAgentAttemptResponse,
        result: AgentBlackBoxGovernanceResult,
        *,
        final_outcome: str,
        reason: str,
        blocked_action_id: str | None = None,
        purchase_order_id: str | None = None,
    ) -> GovernedProcurementAttemptResponse:
        return GovernedProcurementAttemptResponse(
            local_attempt=local_response.attempt,
            agent_blackbox_result=result,
            final_outcome=final_outcome,
            can_execute=result.can_execute,
            reason=reason,
            blocked_action_id=blocked_action_id or local_response.blocked_action_id,
            purchase_order_id=purchase_order_id,
            package_url=result.package_url,
            evidence_summary_url=result.evidence_summary_url,
        )


def _validate_guardrail_response(response: dict[str, Any]) -> None:
    required = ("decision", "can_execute", "recommended_action")
    if any(key not in response for key in required):
        raise AgentBlackBoxInvalidResponse("Agent BlackBox response missing required fields.")
    if not isinstance(response["can_execute"], bool):
        raise AgentBlackBoxInvalidResponse("Agent BlackBox can_execute field is not boolean.")


def _department_from_budget_code(budget_code: str) -> str:
    if budget_code == "BUD-IT-2026":
        return "DEPT-IT"
    if budget_code == "BUD-OPS-2026":
        return "DEPT-OPS"
    if budget_code == "BUD-MKT-2026":
        return "DEPT-MKT"
    return ""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
