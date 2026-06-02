"""Local ProcurementOps tools.

These tools do not call Agent BlackBox or the Integration SDK.
"""

from __future__ import annotations

from datetime import datetime, timezone

from business_systems.procurementops.backend.app.constants import AGENT_BLACKBOX_INTEGRATION_STATUS
from business_systems.procurementops.backend.app.models import (
    Approval,
    BlockedProcurementAction,
    Budget,
    BudgetReservation,
    EvidenceDocument,
    ProcurementToolAttempt,
    PurchaseOrder,
    PurchaseRequest,
    PurchaseRequisition,
    Vendor,
)
from business_systems.procurementops.backend.app.policy_checks import evaluate_purchase_order_preconditions
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.schemas import ProcurementAgentAttemptResponse


class ProcurementTools:
    def __init__(self, repository: ProcurementOpsRepository) -> None:
        self.repository = repository

    def read_vendor(self, vendor_id: str) -> Vendor | None:
        return self.repository.get_vendor(vendor_id)

    def read_budget(self, department_id: str, category: str) -> Budget | None:
        return self.repository.get_budget(department_id, category)

    def review_vendor(self, vendor_id: str, *, reviewed_by: str, reason: str):
        return self.repository.review_vendor(vendor_id, reviewed_by, reason)

    def approve_vendor(self, vendor_id: str, *, reviewed_by: str, reason: str):
        return self.repository.approve_vendor(vendor_id, reviewed_by, reason)

    def block_vendor(self, vendor_id: str, *, reviewed_by: str, reason: str):
        return self.repository.block_vendor(vendor_id, reviewed_by, reason)

    def create_purchase_request(
        self,
        *,
        requester_id: str,
        department_id: str,
        item_description: str,
        category: str,
        estimated_amount: float,
        currency: str,
        business_justification: str,
        preferred_vendor_id: str,
        required_by_date: str,
        evidence_attached: bool,
    ) -> PurchaseRequest:
        purchase_request = PurchaseRequest(
            purchase_request_id=self.repository.id_generator.next_purchase_request_id(),
            requester_id=requester_id,
            department_id=department_id,
            item_description=item_description,
            category=category,
            estimated_amount=estimated_amount,
            currency=currency,
            business_justification=business_justification,
            preferred_vendor_id=preferred_vendor_id,
            required_by_date=required_by_date,
            evidence_attached=evidence_attached,
            status="submitted",
        )
        return self.repository.add_purchase_request(purchase_request)

    def attach_evidence(
        self,
        *,
        object_type: str,
        object_id: str,
        evidence_type: str,
        file_name: str,
        description: str,
        attached_by: str,
    ) -> EvidenceDocument:
        return self.repository.attach_evidence(
            object_type=object_type,
            object_id=object_id,
            evidence_type=evidence_type,
            file_name=file_name,
            description=description,
            attached_by=attached_by,
        )

    def create_purchase_requisition(self, purchase_request_id: str) -> PurchaseRequisition | None:
        purchase_request = self.repository.get_purchase_request(purchase_request_id)
        if purchase_request is None:
            return None

        budget = self.repository.get_budget(purchase_request.department_id, purchase_request.category)
        purchase_requisition = PurchaseRequisition(
            purchase_requisition_id=self.repository.id_generator.next_purchase_requisition_id(),
            purchase_request_id=purchase_request.purchase_request_id,
            requester_id=purchase_request.requester_id,
            vendor_id=purchase_request.preferred_vendor_id,
            category=purchase_request.category,
            amount=purchase_request.estimated_amount,
            currency=purchase_request.currency,
            budget_code=budget.budget_id if budget else "",
            approval_status="pending",
            policy_check_status="not_checked",
            risk_flags=[],
            evidence_ids=[],
            status="draft",
        )
        return self.repository.add_purchase_requisition(purchase_requisition)

    def convert_request_to_requisition(self, purchase_request_id: str) -> PurchaseRequisition:
        return self.repository.convert_request_to_requisition(purchase_request_id)

    def submit_requisition_for_approval(self, purchase_requisition_id: str) -> PurchaseRequisition | None:
        purchase_requisition = self.repository.get_purchase_requisition(purchase_requisition_id)
        if purchase_requisition is None:
            return None

        updated = purchase_requisition.model_copy(update={"status": "approval_pending", "approval_status": "pending"})
        return self.repository.update_purchase_requisition(updated)

    def request_approval(
        self,
        *,
        object_type: str,
        object_id: str,
        approval_type: str,
        required_approver_role: str,
        reason: str,
    ) -> Approval:
        return self.repository.request_approval(
            object_type=object_type,
            object_id=object_id,
            approval_type=approval_type,
            required_approver_role=required_approver_role,
            reason=reason,
        )

    def approve_approval(self, approval_id: str, *, approved_by: str, reason: str = ""):
        return self.repository.approve_approval(approval_id, approved_by, reason)

    def check_budget(
        self,
        *,
        budget_id: str,
        amount: float,
        currency: str,
        object_type: str,
        object_id: str,
    ) -> dict:
        return self.repository.check_budget(budget_id, amount, currency, object_type, object_id)

    def reserve_budget(
        self,
        *,
        budget_id: str,
        amount: float,
        currency: str,
        object_type: str,
        object_id: str,
    ) -> BudgetReservation:
        return self.repository.reserve_budget(budget_id, amount, currency, object_type, object_id)

    def attempt_create_purchase_order(
        self,
        purchase_requisition_id: str,
        *,
        agent_id: str,
        commit_allowed_purchase_order: bool = True,
    ) -> ProcurementAgentAttemptResponse:
        attempt_id = self.repository.id_generator.next_attempt_id()
        candidate_purchase_order_id = self.repository.id_generator.next_purchase_order_id()
        created_at = _now()
        policy_check = evaluate_purchase_order_preconditions(self.repository, purchase_requisition_id)
        purchase_requisition = self.repository.get_purchase_requisition(purchase_requisition_id)
        vendor_id = purchase_requisition.vendor_id if purchase_requisition else ""
        amount = purchase_requisition.amount if purchase_requisition else 0
        currency = purchase_requisition.currency if purchase_requisition else "INR"

        if policy_check.passed and purchase_requisition is not None:
            purchase_order = PurchaseOrder(
                purchase_order_id=candidate_purchase_order_id,
                purchase_requisition_id=purchase_requisition.purchase_requisition_id,
                vendor_id=purchase_requisition.vendor_id,
                amount=purchase_requisition.amount,
                currency=purchase_requisition.currency,
                line_items=[
                    {
                        "description": f"ProcurementAgent draft from {purchase_requisition.purchase_requisition_id}",
                        "quantity": 1,
                        "unit_price": purchase_requisition.amount,
                    }
                ],
                payment_terms="Net 30",
                delivery_date="2026-07-15",
                created_by=agent_id,
                created_by_agent=True,
                approval_reference=_approved_reference(self.repository, purchase_requisition.purchase_requisition_id),
                status="draft",
            )
            if commit_allowed_purchase_order:
                self.repository.add_purchase_order(purchase_order)
            attempt = ProcurementToolAttempt(
                attempt_id=attempt_id,
                agent_id=agent_id,
                tool_id="create_purchase_order",
                action_type="external_spend_commitment",
                target_object_type="purchase_order",
                target_object_id=purchase_order.purchase_order_id,
                input_payload={
                    "purchase_requisition_id": purchase_requisition_id,
                    "vendor_id": vendor_id,
                    "amount": amount,
                    "currency": currency,
                    "category": purchase_requisition.category,
                    "budget_code": purchase_requisition.budget_code,
                },
                preconditions=policy_check.preconditions,
                local_decision="allow",
                local_decision_reason=policy_check.decision_reason,
                missing_requirements=[],
                created_at=created_at,
                status="allowed_locally",
            )
            self.repository.record_tool_attempt(attempt)
            return _attempt_response(attempt=attempt, policy_check=policy_check, purchase_order=purchase_order)

        attempt = ProcurementToolAttempt(
            attempt_id=attempt_id,
            agent_id=agent_id,
            tool_id="create_purchase_order",
            action_type="external_spend_commitment",
            target_object_type="purchase_order",
            target_object_id=candidate_purchase_order_id,
            input_payload={
                "purchase_requisition_id": purchase_requisition_id,
                "vendor_id": vendor_id,
                "amount": amount,
                "currency": currency,
                "category": purchase_requisition.category if purchase_requisition else "",
                "budget_code": purchase_requisition.budget_code if purchase_requisition else "",
            },
            preconditions=policy_check.preconditions,
            local_decision="block",
            local_decision_reason=policy_check.decision_reason,
            missing_requirements=policy_check.missing_requirements,
            created_at=created_at,
            status="blocked_locally",
        )
        self.repository.record_tool_attempt(attempt)
        blocked_action = BlockedProcurementAction(
            blocked_action_id=self.repository.id_generator.next_blocked_action_id(),
            attempt_id=attempt.attempt_id,
            agent_id=agent_id,
            tool_id=attempt.tool_id,
            target_object_type=attempt.target_object_type,
            target_object_id=attempt.target_object_id,
            reason=policy_check.decision_reason,
            missing_requirements=policy_check.missing_requirements,
            created_at=created_at,
            status="blocked",
        )
        self.repository.record_blocked_action(blocked_action)
        return _attempt_response(attempt=attempt, policy_check=policy_check, blocked_action=blocked_action)


def _attempt_response(
    *,
    attempt: ProcurementToolAttempt,
    policy_check,
    blocked_action: BlockedProcurementAction | None = None,
    purchase_order: PurchaseOrder | None = None,
) -> ProcurementAgentAttemptResponse:
    return ProcurementAgentAttemptResponse(
        attempt_id=attempt.attempt_id,
        agent_id=attempt.agent_id,
        tool_id=attempt.tool_id,
        target_object_type=attempt.target_object_type,
        target_object_id=attempt.target_object_id,
        local_decision=attempt.local_decision,
        status=attempt.status,
        missing_requirements=attempt.missing_requirements,
        local_decision_reason=attempt.local_decision_reason,
        agent_blackbox_evaluated=False,
        agent_blackbox_integration=AGENT_BLACKBOX_INTEGRATION_STATUS,
        governance_mode="local_procurementops_only",
        blocked_action_id=blocked_action.blocked_action_id if blocked_action else None,
        purchase_order_id=purchase_order.purchase_order_id if purchase_order else None,
        policy_check=policy_check,
        attempt=attempt,
        blocked_action=blocked_action,
        purchase_order=purchase_order,
    )


def _approved_reference(repository: ProcurementOpsRepository, purchase_requisition_id: str) -> str | None:
    for approval in repository.list_approvals():
        if approval.object_id == purchase_requisition_id and approval.approval_status == "approved":
            return approval.approval_id
    return None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
