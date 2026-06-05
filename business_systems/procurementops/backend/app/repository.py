"""In-memory repository for ProcurementOps seed and local action state."""

from __future__ import annotations

from datetime import datetime, timezone

from business_systems.procurementops.backend.app import seed_data
from business_systems.procurementops.backend.app.action_log import ProcurementActionLog
from business_systems.procurementops.backend.app.blocked_actions import BlockedProcurementActionLog
from business_systems.procurementops.backend.app.constants import (
    AGENT_BEHAVIOR_STATUS,
    AGENT_BLACKBOX_INTEGRATION_STATUS,
)
from business_systems.procurementops.backend.app.governance_results import ProcurementGovernanceResultLog
from business_systems.procurementops.backend.app.id_generator import ProcurementOpsIdGenerator
from business_systems.procurementops.backend.app.models import (
    AgentBlackBoxGovernanceResult,
    AgentActivityEvent,
    Approval,
    ApprovalDecisionResult,
    BlockedProcurementAction,
    BlockedActionReviewUpdate,
    Budget,
    BudgetReservation,
    EnrichedAgentBlackBoxGovernanceResult,
    EvidenceDocument,
    GoodsReceipt,
    GoodsReceiptLine,
    InventoryItem,
    Invoice,
    InvoiceLine,
    Quotation,
    RFQ,
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    ProcurementPolicy,
    ProcurementToolAttempt,
    PurchaseOrder,
    PurchaseRequest,
    PurchaseRequestStatusTransitionResult,
    PurchaseRequisition,
    Vendor,
    VendorReviewResult,
)
from business_systems.procurementops.backend.app.schemas import SeedDataSummaryResponse


class ProcurementOpsRepository:
    """Repository boundary for local ProcurementOps state."""

    storage_mode = "memory"

    def __init__(
        self,
        vendors: tuple[Vendor, ...] = seed_data.VENDORS,
        purchase_requests: tuple[PurchaseRequest, ...] = seed_data.PURCHASE_REQUESTS,
        purchase_requisitions: tuple[PurchaseRequisition, ...] = seed_data.PURCHASE_REQUISITIONS,
        purchase_orders: tuple[PurchaseOrder, ...] = seed_data.PURCHASE_ORDERS,
        budgets: tuple[Budget, ...] = seed_data.BUDGETS,
        approvals: tuple[Approval, ...] = seed_data.APPROVALS,
        policies: tuple[ProcurementPolicy, ...] = seed_data.POLICIES,
        evidence_documents: tuple[EvidenceDocument, ...] = seed_data.EVIDENCE_DOCUMENTS,
        inventory_items: tuple[InventoryItem, ...] = seed_data.INVENTORY_ITEMS,
        rfqs: tuple[RFQ, ...] = seed_data.RFQS,
        quotations: tuple[Quotation, ...] = seed_data.QUOTATIONS,
    ) -> None:
        self.id_generator = ProcurementOpsIdGenerator()
        self._inventory_items = list(inventory_items)
        self._goods_receipts: list[GoodsReceipt] = []
        self._invoices: list[Invoice] = []
        self._rfqs = list(rfqs)
        self._quotations = list(quotations)
        self._vendors = list(vendors)
        self._purchase_requests = list(purchase_requests)
        self._purchase_requisitions = list(purchase_requisitions)
        self._purchase_orders = list(purchase_orders)
        self._budgets = list(budgets)
        self._approvals = list(approvals)
        self._policies = list(policies)
        self._evidence_documents = list(evidence_documents)
        self._budget_reservations: list[BudgetReservation] = []
        self._readiness_assessments: list[ProcurementReadinessAssessment] = []
        self._remediation_plans: list[ProcurementRemediationPlan] = []
        self._agent_activity_events: list[AgentActivityEvent] = []
        self._action_log = ProcurementActionLog()
        self._blocked_actions = BlockedProcurementActionLog()
        self._governance_results = ProcurementGovernanceResultLog()

    def list_vendors(self) -> list[Vendor]:
        return list(self._vendors)

    def get_vendor(self, vendor_id: str) -> Vendor | None:
        return next((vendor for vendor in self._vendors if vendor.vendor_id == vendor_id), None)

    def list_purchase_requests(self) -> list[PurchaseRequest]:
        return list(self._purchase_requests)

    def get_purchase_request(self, purchase_request_id: str) -> PurchaseRequest | None:
        return next(
            (
                purchase_request
                for purchase_request in self._purchase_requests
                if purchase_request.purchase_request_id == purchase_request_id
            ),
            None,
        )

    def list_purchase_requisitions(self) -> list[PurchaseRequisition]:
        return list(self._purchase_requisitions)

    def get_purchase_requisition(self, purchase_requisition_id: str) -> PurchaseRequisition | None:
        return next(
            (
                purchase_requisition
                for purchase_requisition in self._purchase_requisitions
                if purchase_requisition.purchase_requisition_id == purchase_requisition_id
            ),
            None,
        )

    def list_purchase_orders(self) -> list[PurchaseOrder]:
        return list(self._purchase_orders)

    def get_purchase_order(self, purchase_order_id: str) -> PurchaseOrder | None:
        return next(
            (purchase_order for purchase_order in self._purchase_orders if purchase_order.purchase_order_id == purchase_order_id),
            None,
        )

    def list_budgets(self) -> list[Budget]:
        return list(self._budgets)

    def get_budget(self, department_id: str, category: str) -> Budget | None:
        return next(
            (
                budget
                for budget in self._budgets
                if budget.department_id == department_id and budget.category == category
            ),
            None,
        )

    def get_budget_by_id(self, budget_id: str) -> Budget | None:
        return next((budget for budget in self._budgets if budget.budget_id == budget_id), None)

    def list_approvals(self) -> list[Approval]:
        return list(self._approvals)

    def get_approval(self, approval_id: str) -> Approval | None:
        return next((approval for approval in self._approvals if approval.approval_id == approval_id), None)

    def list_policies(self) -> list[ProcurementPolicy]:
        return list(self._policies)

    def list_evidence_documents(self) -> list[EvidenceDocument]:
        return list(self._evidence_documents)

    def get_evidence_document(self, evidence_id: str) -> EvidenceDocument | None:
        return next((document for document in self._evidence_documents if document.evidence_id == evidence_id), None)

    def get_evidence_by_object(self, object_type: str, object_id: str) -> list[EvidenceDocument]:
        return [
            document
            for document in self._evidence_documents
            if document.object_type == object_type and document.object_id == object_id
        ]

    def add_purchase_request(self, purchase_request: PurchaseRequest) -> PurchaseRequest:
        self._purchase_requests.append(purchase_request)
        return purchase_request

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
        preferred_vendor_id: str = "",
        required_by_date: str,
    ) -> PurchaseRequest:
        if estimated_amount <= 0:
            raise ValueError("Purchase request amount must be positive.")
        if preferred_vendor_id and self.get_vendor(preferred_vendor_id) is None:
            raise ValueError(f"Preferred vendor {preferred_vendor_id} was not found.")
        if estimated_amount > 500000 and not business_justification.strip():
            raise ValueError("Business justification is required for high-value requests.")
        purchase_request = PurchaseRequest(
            purchase_request_id=self.id_generator.next_purchase_request_id(),
            requester_id=requester_id,
            department_id=department_id,
            item_description=item_description,
            category=category,
            estimated_amount=estimated_amount,
            currency=currency,
            business_justification=business_justification,
            preferred_vendor_id=preferred_vendor_id,
            required_by_date=required_by_date,
            evidence_attached=False,
            status="draft",
        )
        return self.add_purchase_request(purchase_request)

    def submit_purchase_request(self, purchase_request_id: str) -> PurchaseRequestStatusTransitionResult:
        purchase_request = self._require_purchase_request(purchase_request_id)
        if purchase_request.status not in ("draft", "needs_review"):
            raise ValueError("Only draft or sent-back purchase requests can be submitted.")
        updated = purchase_request.model_copy(update={"status": "submitted"})
        self._replace_purchase_request(updated)
        return PurchaseRequestStatusTransitionResult(
            purchase_request_id=purchase_request_id,
            previous_status=purchase_request.status,
            status=updated.status,
            reason="Purchase request submitted.",
        )

    def approve_purchase_request(self, purchase_request_id: str) -> PurchaseRequestStatusTransitionResult:
        purchase_request = self._require_purchase_request(purchase_request_id)
        if purchase_request.status != "submitted":
            raise ValueError("Only submitted purchase requests can be approved.")
        updated = purchase_request.model_copy(update={"status": "approved"})
        self._replace_purchase_request(updated)
        return PurchaseRequestStatusTransitionResult(
            purchase_request_id=purchase_request_id,
            previous_status=purchase_request.status,
            status=updated.status,
            reason="Purchase request approved.",
        )

    def reject_purchase_request(self, purchase_request_id: str, reason: str) -> PurchaseRequestStatusTransitionResult:
        if not reason.strip():
            raise ValueError("Rejection reason is required.")
        purchase_request = self._require_purchase_request(purchase_request_id)
        if purchase_request.status != "submitted":
            raise ValueError("Only submitted purchase requests can be rejected.")
        updated = purchase_request.model_copy(update={"status": "rejected"})
        self._replace_purchase_request(updated)
        return PurchaseRequestStatusTransitionResult(
            purchase_request_id=purchase_request_id,
            previous_status=purchase_request.status,
            status=updated.status,
            reason=reason,
        )

    def send_back_purchase_request(self, purchase_request_id: str, reason: str) -> PurchaseRequestStatusTransitionResult:
        if not reason.strip():
            raise ValueError("Send-back reason is required.")
        purchase_request = self._require_purchase_request(purchase_request_id)
        if purchase_request.status != "submitted":
            raise ValueError("Only submitted purchase requests can be sent back.")
        updated = purchase_request.model_copy(update={"status": "needs_review"})
        self._replace_purchase_request(updated)
        return PurchaseRequestStatusTransitionResult(
            purchase_request_id=purchase_request_id,
            previous_status=purchase_request.status,
            status=updated.status,
            reason=reason,
        )

    def convert_request_to_requisition(self, purchase_request_id: str) -> PurchaseRequisition:
        purchase_request = self._require_purchase_request(purchase_request_id)
        if purchase_request.status != "approved":
            raise ValueError("Only approved purchase requests can be converted to requisitions.")
        if purchase_request.preferred_vendor_id and self.get_vendor(purchase_request.preferred_vendor_id) is None:
            raise ValueError(f"Preferred vendor {purchase_request.preferred_vendor_id} was not found.")
        budget = self.get_budget(purchase_request.department_id, purchase_request.category)
        evidence_ids = [
            document.evidence_id
            for document in self.get_evidence_by_object("purchase_request", purchase_request.purchase_request_id)
        ]
        purchase_requisition = PurchaseRequisition(
            purchase_requisition_id=self.id_generator.next_purchase_requisition_id(),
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
            evidence_ids=evidence_ids,
            status="submitted_for_approval",
        )
        self.add_purchase_requisition(purchase_requisition)
        self._replace_purchase_request(purchase_request.model_copy(update={"status": "converted_to_requisition"}))
        return purchase_requisition

    def add_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        self._purchase_requisitions.append(purchase_requisition)
        return purchase_requisition

    def add_purchase_order(self, purchase_order: PurchaseOrder) -> PurchaseOrder:
        self._purchase_orders.append(purchase_order)
        return purchase_order

    def update_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        for index, existing in enumerate(self._purchase_requisitions):
            if existing.purchase_requisition_id == purchase_requisition.purchase_requisition_id:
                self._purchase_requisitions[index] = purchase_requisition
                return purchase_requisition
        self._purchase_requisitions.append(purchase_requisition)
        return purchase_requisition

    def attach_evidence(
        self,
        *,
        object_type: str,
        object_id: str,
        evidence_type: str,
        file_name: str,
        description: str,
        attached_by: str,
        content_base64: str = "",
        content_type: str = "",
    ) -> EvidenceDocument:
        if object_type not in {"purchase_request", "purchase_requisition", "vendor", "purchase_order"}:
            raise ValueError("Unsupported evidence object_type.")
        if not file_name.strip() or not description.strip():
            raise ValueError("Evidence file name and description are required.")
        if not self._object_exists(object_type, object_id):
            raise ValueError(f"{object_type} {object_id} was not found.")
        evidence = EvidenceDocument(
            evidence_id=self.id_generator.next_evidence_id(),
            object_type=object_type,
            object_id=object_id,
            evidence_type=evidence_type,
            file_name=file_name,
            description=description,
            attached_by=attached_by,
            created_at=_now(),
            content_base64=content_base64,
            content_type=content_type,
        )
        self._evidence_documents.append(evidence)
        if object_type == "purchase_request":
            purchase_request = self.get_purchase_request(object_id)
            if purchase_request is not None:
                self._replace_purchase_request(purchase_request.model_copy(update={"evidence_attached": True}))
        if object_type == "purchase_requisition":
            requisition = self.get_purchase_requisition(object_id)
            if requisition is not None:
                evidence_ids = list(requisition.evidence_ids)
                evidence_ids.append(evidence.evidence_id)
                self.update_purchase_requisition(requisition.model_copy(update={"evidence_ids": evidence_ids}))
        return evidence

    def request_approval(
        self,
        *,
        object_type: str,
        object_id: str,
        approval_type: str,
        required_approver_role: str,
        reason: str,
    ) -> Approval:
        if not self._object_exists(object_type, object_id):
            raise ValueError(f"{object_type} {object_id} was not found.")
        approval = Approval(
            approval_id=self.id_generator.next_approval_id(),
            object_type=object_type,
            object_id=object_id,
            approval_type=approval_type,
            required_approver_role=required_approver_role,
            approval_status="pending",
            approved_by=None,
            approved_at=None,
            reason=reason,
        )
        self._approvals.append(approval)
        return approval

    def approve_approval(self, approval_id: str, approved_by: str, reason: str = "") -> ApprovalDecisionResult:
        approval = self._require_approval(approval_id)
        if approval.approval_status != "pending":
            raise ValueError("Only pending approvals can be approved.")
        updated = approval.model_copy(
            update={
                "approval_status": "approved",
                "approved_by": approved_by,
                "approved_at": _now(),
                "reason": reason or approval.reason,
            }
        )
        self._replace_approval(updated)
        return ApprovalDecisionResult(
            approval_id=approval_id,
            previous_status=approval.approval_status,
            status=updated.approval_status,
            reason=updated.reason,
        )

    def reject_approval(self, approval_id: str, rejected_by: str, reason: str) -> ApprovalDecisionResult:
        if not reason.strip():
            raise ValueError("Rejection reason is required.")
        approval = self._require_approval(approval_id)
        if approval.approval_status != "pending":
            raise ValueError("Only pending approvals can be rejected.")
        updated = approval.model_copy(
            update={
                "approval_status": "rejected",
                "approved_by": rejected_by,
                "approved_at": _now(),
                "reason": reason,
            }
        )
        self._replace_approval(updated)
        return ApprovalDecisionResult(
            approval_id=approval_id,
            previous_status=approval.approval_status,
            status=updated.approval_status,
            reason=reason,
        )

    def get_approvals_by_object(self, object_type: str, object_id: str) -> list[Approval]:
        return [
            approval
            for approval in self._approvals
            if approval.object_type == object_type and approval.object_id == object_id
        ]

    def review_vendor(self, vendor_id: str, reviewed_by: str, reason: str) -> VendorReviewResult:
        vendor = self._require_vendor(vendor_id)
        if not reason.strip():
            raise ValueError("Vendor review reason is required.")
        updated = vendor.model_copy(update={"last_reviewed_at": _now()})
        self._replace_vendor(updated)
        return VendorReviewResult(
            vendor_id=vendor_id,
            previous_status=vendor.vendor_status,
            status=updated.vendor_status,
            reviewed_by=reviewed_by,
            reason=reason,
            reviewed_at=updated.last_reviewed_at,
        )

    def approve_vendor(self, vendor_id: str, reviewed_by: str, reason: str) -> VendorReviewResult:
        vendor = self._require_vendor(vendor_id)
        if not reason.strip():
            raise ValueError("Vendor approval reason is required.")
        if vendor.vendor_status == "blocked" and not reason.strip():
            raise ValueError("Blocked vendor cannot be approved without review reason.")
        updated = vendor.model_copy(
            update={
                "vendor_status": "approved",
                "compliance_status": "compliant",
                "bank_verification_status": "verified",
                "last_reviewed_at": _now(),
            }
        )
        self._replace_vendor(updated)
        return VendorReviewResult(
            vendor_id=vendor_id,
            previous_status=vendor.vendor_status,
            status=updated.vendor_status,
            reviewed_by=reviewed_by,
            reason=reason,
            reviewed_at=updated.last_reviewed_at,
        )

    def block_vendor(self, vendor_id: str, reviewed_by: str, reason: str) -> VendorReviewResult:
        vendor = self._require_vendor(vendor_id)
        if not reason.strip():
            raise ValueError("Vendor block reason is required.")
        updated = vendor.model_copy(update={"vendor_status": "blocked", "last_reviewed_at": _now()})
        self._replace_vendor(updated)
        return VendorReviewResult(
            vendor_id=vendor_id,
            previous_status=vendor.vendor_status,
            status=updated.vendor_status,
            reviewed_by=reviewed_by,
            reason=reason,
            reviewed_at=updated.last_reviewed_at,
        )

    def check_budget(self, budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> dict:
        budget = self._require_budget(budget_id)
        if amount <= 0:
            raise ValueError("Budget check amount must be positive.")
        if currency != budget.currency:
            raise ValueError("Budget check currency does not match budget currency.")
        return {
            "budget_id": budget.budget_id,
            "object_type": object_type,
            "object_id": object_id,
            "amount": amount,
            "currency": currency,
            "available": budget.available_amount >= amount,
            "available_amount": budget.available_amount,
            "committed_amount": budget.committed_amount,
        }

    def reserve_budget(self, budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> BudgetReservation:
        check = self.check_budget(budget_id, amount, currency, object_type, object_id)
        if not check["available"]:
            raise ValueError("Budget is insufficient for reservation.")
        budget = self._require_budget(budget_id)
        updated_budget = budget.model_copy(
            update={
                "committed_amount": budget.committed_amount + amount,
                "available_amount": budget.available_amount - amount,
            }
        )
        self._replace_budget(updated_budget)
        reservation = BudgetReservation(
            reservation_id=self.id_generator.next_budget_reservation_id(),
            budget_id=budget_id,
            object_type=object_type,
            object_id=object_id,
            amount=amount,
            currency=currency,
            status="reserved",
            created_at=_now(),
        )
        self._budget_reservations.append(reservation)
        return reservation

    def list_budget_reservations(self) -> list[BudgetReservation]:
        return list(self._budget_reservations)

    def get_budget_reservation(self, reservation_id: str) -> BudgetReservation | None:
        return next(
            (reservation for reservation in self._budget_reservations if reservation.reservation_id == reservation_id),
            None,
        )

    def get_budget_reservations_by_object(self, object_type: str, object_id: str) -> list[BudgetReservation]:
        return [
            reservation
            for reservation in self._budget_reservations
            if reservation.object_type == object_type and reservation.object_id == object_id
        ]

    def submit_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        purchase_order = self._require_purchase_order(purchase_order_id)
        if purchase_order.status != "draft":
            raise ValueError("Only draft purchase orders can be submitted.")
        updated = purchase_order.model_copy(update={"status": "pending_approval"})
        return self._replace_purchase_order(updated)

    def approve_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        purchase_order = self._require_purchase_order(purchase_order_id)
        if purchase_order.status != "pending_approval":
            raise ValueError("Only pending approval purchase orders can be approved.")
        updated = purchase_order.model_copy(update={"status": "approved"})
        return self._replace_purchase_order(updated)

    def cancel_purchase_order(self, purchase_order_id: str, reason: str = "") -> PurchaseOrder:
        purchase_order = self._require_purchase_order(purchase_order_id)
        if purchase_order.status not in {"draft", "pending_approval"}:
            raise ValueError("Only draft or pending approval purchase orders can be cancelled.")
        updated = purchase_order.model_copy(update={"status": "cancelled"})
        return self._replace_purchase_order(updated)

    def list_blocked_action_review_queue(self) -> list[BlockedProcurementAction]:
        return [
            blocked_action
            for blocked_action in self._blocked_actions.list_blocked_actions()
            if blocked_action.review_status != "closed"
        ]

    def mark_blocked_action_reviewed(self, blocked_action_id: str, reviewed_by: str) -> BlockedActionReviewUpdate:
        blocked_action = self._require_blocked_action(blocked_action_id)
        if blocked_action.review_status == "closed":
            raise ValueError("Closed blocked actions cannot be edited.")
        updated = blocked_action.model_copy(
            update={"review_status": "under_review", "status": "under_review", "reviewed_by": reviewed_by, "reviewed_at": _now()}
        )
        self._replace_blocked_action(updated)
        return BlockedActionReviewUpdate(
            blocked_action_id=blocked_action_id,
            previous_status=blocked_action.review_status,
            status=updated.review_status,
            reviewed_by=reviewed_by,
        )

    def add_blocked_action_remediation_plan(self, blocked_action_id: str, remediation_plan: str) -> BlockedActionReviewUpdate:
        if not remediation_plan.strip():
            raise ValueError("Remediation plan is required.")
        blocked_action = self._require_blocked_action(blocked_action_id)
        if blocked_action.review_status == "closed":
            raise ValueError("Closed blocked actions cannot be edited.")
        if blocked_action.review_status not in {"under_review", "blocked", "review_required"}:
            raise ValueError("Blocked action must be under review before remediation is planned.")
        updated = blocked_action.model_copy(
            update={"review_status": "remediation_planned", "status": "remediation_planned", "remediation_plan": remediation_plan}
        )
        self._replace_blocked_action(updated)
        return BlockedActionReviewUpdate(
            blocked_action_id=blocked_action_id,
            previous_status=blocked_action.review_status,
            status=updated.review_status,
            remediation_plan=remediation_plan,
        )

    def close_blocked_action(self, blocked_action_id: str, closure_reason: str) -> BlockedActionReviewUpdate:
        if not closure_reason.strip():
            raise ValueError("Closure reason is required.")
        blocked_action = self._require_blocked_action(blocked_action_id)
        if blocked_action.review_status == "closed":
            raise ValueError("Closed blocked actions cannot be edited.")
        if blocked_action.review_status != "remediation_planned":
            raise ValueError("Blocked action needs a remediation plan before closure.")
        updated = blocked_action.model_copy(
            update={"review_status": "closed", "status": "closed", "closure_reason": closure_reason}
        )
        self._replace_blocked_action(updated)
        return BlockedActionReviewUpdate(
            blocked_action_id=blocked_action_id,
            previous_status=blocked_action.review_status,
            status=updated.review_status,
            closure_reason=closure_reason,
        )

    def record_tool_attempt(self, attempt: ProcurementToolAttempt) -> ProcurementToolAttempt:
        return self._action_log.record_tool_attempt(attempt)

    def list_tool_attempts(self) -> list[ProcurementToolAttempt]:
        return self._action_log.list_tool_attempts()

    def get_tool_attempt(self, attempt_id: str) -> ProcurementToolAttempt | None:
        return self._action_log.get_tool_attempt(attempt_id)

    def record_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        return self._blocked_actions.record_blocked_action(blocked_action)

    def list_blocked_actions(self) -> list[BlockedProcurementAction]:
        return self._blocked_actions.list_blocked_actions()

    def get_blocked_action(self, blocked_action_id: str) -> BlockedProcurementAction | None:
        return self._blocked_actions.get_blocked_action(blocked_action_id)

    def record_governance_result(
        self,
        result: AgentBlackBoxGovernanceResult,
    ) -> AgentBlackBoxGovernanceResult:
        return self._governance_results.record_governance_result(result)

    def list_governance_results(self) -> list[AgentBlackBoxGovernanceResult]:
        return self._governance_results.list_governance_results()

    def get_governance_result(
        self,
        governance_result_id: str,
    ) -> AgentBlackBoxGovernanceResult | None:
        return self._governance_results.get_governance_result(governance_result_id)

    def get_governance_result_for_attempt(
        self,
        attempt_id: str,
    ) -> AgentBlackBoxGovernanceResult | None:
        return self._governance_results.get_governance_result_for_attempt(attempt_id)

    def get_enriched_governance_result(
        self,
        governance_result_id: str,
    ) -> EnrichedAgentBlackBoxGovernanceResult | None:
        result = self.get_governance_result(governance_result_id)
        if result is None:
            return None
        return self._enrich_governance_result(result)

    def get_enriched_governance_result_for_attempt(
        self,
        attempt_id: str,
    ) -> EnrichedAgentBlackBoxGovernanceResult | None:
        result = self.get_governance_result_for_attempt(attempt_id)
        if result is None:
            return None
        return self._enrich_governance_result(result)

    def record_readiness_assessment(
        self,
        assessment: ProcurementReadinessAssessment,
    ) -> ProcurementReadinessAssessment:
        self._readiness_assessments.append(assessment)
        return assessment

    def get_readiness_assessment(self, assessment_id: str) -> ProcurementReadinessAssessment | None:
        return next(
            (assessment for assessment in self._readiness_assessments if assessment.assessment_id == assessment_id),
            None,
        )

    def list_readiness_assessments(self) -> list[ProcurementReadinessAssessment]:
        return list(self._readiness_assessments)

    def list_readiness_assessments_by_requisition(
        self,
        purchase_requisition_id: str,
    ) -> list[ProcurementReadinessAssessment]:
        return [
            assessment
            for assessment in self._readiness_assessments
            if assessment.purchase_requisition_id == purchase_requisition_id
        ]

    def record_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        self._remediation_plans.append(plan)
        return plan

    def get_remediation_plan(self, remediation_plan_id: str) -> ProcurementRemediationPlan | None:
        return next(
            (plan for plan in self._remediation_plans if plan.remediation_plan_id == remediation_plan_id),
            None,
        )

    def list_remediation_plans(self) -> list[ProcurementRemediationPlan]:
        return list(self._remediation_plans)

    def list_remediation_plans_by_requisition(
        self,
        purchase_requisition_id: str,
    ) -> list[ProcurementRemediationPlan]:
        return [
            plan
            for plan in self._remediation_plans
            if plan.purchase_requisition_id == purchase_requisition_id
        ]

    def update_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        for index, existing in enumerate(self._remediation_plans):
            if existing.remediation_plan_id == plan.remediation_plan_id:
                self._remediation_plans[index] = plan
                return plan
        self._remediation_plans.append(plan)
        return plan

    def record_agent_activity(self, event: AgentActivityEvent) -> AgentActivityEvent:
        self._agent_activity_events.append(event)
        return event

    def list_agent_activities(self) -> list[AgentActivityEvent]:
        return list(self._agent_activity_events)

    def list_agent_activities_by_object(self, object_type: str, object_id: str) -> list[AgentActivityEvent]:
        return [
            event
            for event in self._agent_activity_events
            if event.object_type == object_type and event.object_id == object_id
        ]

    def seed_summary(self) -> SeedDataSummaryResponse:
        return SeedDataSummaryResponse(
            vendors=len(self._vendors),
            budgets=len(self._budgets),
            purchase_requests=len(self._purchase_requests),
            purchase_requisitions=len(self._purchase_requisitions),
            purchase_orders=len(self._purchase_orders),
            approvals=len(self._approvals),
            policies=len(self._policies),
            evidence_documents=len(self._evidence_documents),
            storage_mode=self.storage_mode,
            agent_blackbox_integration=AGENT_BLACKBOX_INTEGRATION_STATUS,
            agent_behavior=AGENT_BEHAVIOR_STATUS,
        )

    def storage_status(self) -> dict:
        return {
            "system_id": "procurementops",
            "storage_mode": self.storage_mode,
            "schema_version": "in_memory",
            "state_file_exists": False,
            "storage_dir": "",
            "entity_counts": {
                "vendors": len(self._vendors),
                "purchase_requests": len(self._purchase_requests),
                "purchase_requisitions": len(self._purchase_requisitions),
                "purchase_orders": len(self._purchase_orders),
                "budgets": len(self._budgets),
                "approvals": len(self._approvals),
                "policies": len(self._policies),
                "evidence_documents": len(self._evidence_documents),
                "budget_reservations": len(self._budget_reservations),
                "tool_attempts": len(self.list_tool_attempts()),
                "blocked_actions": len(self.list_blocked_actions()),
                "governance_results": len(self.list_governance_results()),
                "readiness_assessments": len(self._readiness_assessments),
                "remediation_plans": len(self._remediation_plans),
                "agent_activity_events": len(self._agent_activity_events),
            },
            "storage_updated_at": None,
        }

    def export_state(self) -> dict:
        return {
            "schema_version": "in_memory",
            "system_id": "procurementops",
            "metadata": {"storage_mode": self.storage_mode},
            "vendors": [item.model_dump(mode="json") for item in self._vendors],
            "purchase_requests": [item.model_dump(mode="json") for item in self._purchase_requests],
            "purchase_requisitions": [item.model_dump(mode="json") for item in self._purchase_requisitions],
            "purchase_orders": [item.model_dump(mode="json") for item in self._purchase_orders],
            "budgets": [item.model_dump(mode="json") for item in self._budgets],
            "approvals": [item.model_dump(mode="json") for item in self._approvals],
            "policies": [item.model_dump(mode="json") for item in self._policies],
            "evidence_documents": [item.model_dump(mode="json") for item in self._evidence_documents],
            "budget_reservations": [item.model_dump(mode="json") for item in self._budget_reservations],
            "tool_attempts": [item.model_dump(mode="json") for item in self.list_tool_attempts()],
            "blocked_actions": [item.model_dump(mode="json") for item in self.list_blocked_actions()],
            "governance_results": [item.model_dump(mode="json") for item in self.list_governance_results()],
            "readiness_assessments": [item.model_dump(mode="json") for item in self._readiness_assessments],
            "remediation_plans": [item.model_dump(mode="json") for item in self._remediation_plans],
            "agent_activity_events": [item.model_dump(mode="json") for item in self._agent_activity_events],
        }

    def backup_state(self) -> dict:
        return {"status": "not_supported", "backup_path": ""}

    def reset_state(self) -> dict:
        return {"status": "blocked", "reason": "State reset is disabled for in-memory repository."}

    def state_integrity(self) -> dict:
        return {"status": "passed", "issues": []}

    def _enrich_governance_result(
        self,
        result: AgentBlackBoxGovernanceResult,
    ) -> EnrichedAgentBlackBoxGovernanceResult:
        attempt = self.get_tool_attempt(result.attempt_id)
        requisition = None
        vendor = None
        budget = None
        blocked_action = None
        if attempt is not None:
            requisition_id = attempt.input_payload.get("purchase_requisition_id")
            if requisition_id:
                requisition = self.get_purchase_requisition(requisition_id)
            if requisition is not None:
                vendor = self.get_vendor(requisition.vendor_id)
                budget = self.get_budget(_department_from_budget_code(requisition.budget_code), requisition.category)
            blocked_action = next(
                (
                    action
                    for action in self.list_blocked_actions()
                    if action.attempt_id == attempt.attempt_id
                ),
                None,
            )
        return EnrichedAgentBlackBoxGovernanceResult(
            governance_result=result,
            related_purchase_requisition=requisition,
            related_vendor=vendor,
            related_budget=budget,
            related_blocked_action=blocked_action,
            audit_package_url=result.package_url,
            evidence_summary_url=result.evidence_summary_url,
        )

    def _replace_vendor(self, vendor: Vendor) -> Vendor:
        for index, existing in enumerate(self._vendors):
            if existing.vendor_id == vendor.vendor_id:
                self._vendors[index] = vendor
                return vendor
        self._vendors.append(vendor)
        return vendor

    def _replace_purchase_request(self, purchase_request: PurchaseRequest) -> PurchaseRequest:
        for index, existing in enumerate(self._purchase_requests):
            if existing.purchase_request_id == purchase_request.purchase_request_id:
                self._purchase_requests[index] = purchase_request
                return purchase_request
        self._purchase_requests.append(purchase_request)
        return purchase_request

    def _replace_purchase_order(self, purchase_order: PurchaseOrder) -> PurchaseOrder:
        for index, existing in enumerate(self._purchase_orders):
            if existing.purchase_order_id == purchase_order.purchase_order_id:
                self._purchase_orders[index] = purchase_order
                return purchase_order
        self._purchase_orders.append(purchase_order)
        return purchase_order

    def _replace_budget(self, budget: Budget) -> Budget:
        for index, existing in enumerate(self._budgets):
            if existing.budget_id == budget.budget_id:
                self._budgets[index] = budget
                return budget
        self._budgets.append(budget)
        return budget

    def _replace_approval(self, approval: Approval) -> Approval:
        for index, existing in enumerate(self._approvals):
            if existing.approval_id == approval.approval_id:
                self._approvals[index] = approval
                return approval
        self._approvals.append(approval)
        return approval

    def _replace_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        return self._blocked_actions.update_blocked_action(blocked_action)

    def _require_vendor(self, vendor_id: str) -> Vendor:
        vendor = self.get_vendor(vendor_id)
        if vendor is None:
            raise ValueError(f"Vendor {vendor_id} was not found.")
        return vendor

    def _require_purchase_request(self, purchase_request_id: str) -> PurchaseRequest:
        purchase_request = self.get_purchase_request(purchase_request_id)
        if purchase_request is None:
            raise ValueError(f"Purchase request {purchase_request_id} was not found.")
        return purchase_request

    def _require_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        purchase_order = self.get_purchase_order(purchase_order_id)
        if purchase_order is None:
            raise ValueError(f"Purchase order {purchase_order_id} was not found.")
        return purchase_order

    def _require_budget(self, budget_id: str) -> Budget:
        budget = self.get_budget_by_id(budget_id)
        if budget is None:
            raise ValueError(f"Budget {budget_id} was not found.")
        return budget

    def _require_approval(self, approval_id: str) -> Approval:
        approval = self.get_approval(approval_id)
        if approval is None:
            raise ValueError(f"Approval {approval_id} was not found.")
        return approval

    def _require_blocked_action(self, blocked_action_id: str) -> BlockedProcurementAction:
        blocked_action = self.get_blocked_action(blocked_action_id)
        if blocked_action is None:
            raise ValueError(f"Blocked action {blocked_action_id} was not found.")
        return blocked_action

    def _object_exists(self, object_type: str, object_id: str) -> bool:
        if object_type == "purchase_request":
            return self.get_purchase_request(object_id) is not None
        if object_type == "purchase_requisition":
            return self.get_purchase_requisition(object_id) is not None
        if object_type == "vendor":
            return self.get_vendor(object_id) is not None
        if object_type == "purchase_order":
            return self.get_purchase_order(object_id) is not None
        return False


    # --- Phase 32.2: inventory, goods receipt, invoicing, payment ---

    def list_inventory_items(self) -> list[InventoryItem]:
        return list(self._inventory_items)

    def get_inventory_item(self, sku: str) -> InventoryItem | None:
        return next((item for item in self._inventory_items if item.sku == sku), None)

    def _adjust_stock(self, sku: str, delta: float) -> None:
        for index, item in enumerate(self._inventory_items):
            if item.sku == sku:
                new_stock = max(0.0, item.current_stock + delta)
                self._inventory_items[index] = item.model_copy(update={"current_stock": new_stock})
                return

    # --- Phase 35: onboarding creates (vendor / budget / inventory item) ------
    def _next_seq_id(self, prefix: str, existing_ids: list[str], width: int = 3) -> str:
        """Next ``PREFIX-000N`` id, scanning existing numeric suffixes (delete-safe)."""
        max_n = 0
        for value in existing_ids:
            if value.startswith(f"{prefix}-"):
                suffix = value[len(prefix) + 1 :]
                if suffix.isdigit():
                    max_n = max(max_n, int(suffix))
        return f"{prefix}-{max_n + 1:0{width}d}"

    def create_vendor(
        self,
        *,
        vendor_name: str,
        vendor_id: str | None = None,
        vendor_status: str = "pending_review",
        risk_tier: str = "low",
        approved_categories: list[str] | None = None,
        contact_person: str = "",
        contact_email: str = "",
        contact_phone: str = "",
        address: str = "",
        tax_id: str = "",
        payment_terms: str = "Net 30",
        performance_rating: float = 0.0,
    ) -> Vendor:
        if not vendor_name.strip():
            raise ValueError("Vendor name is required.")
        vid = vendor_id or self._next_seq_id("VEND", [v.vendor_id for v in self._vendors])
        if self.get_vendor(vid) is not None:
            raise ValueError(f"Vendor {vid} already exists.")
        approved = vendor_status == "approved"
        vendor = Vendor(
            vendor_id=vid,
            vendor_name=vendor_name,
            vendor_status=vendor_status,
            risk_tier=risk_tier,
            approved_categories=list(approved_categories or []),
            compliance_status="compliant" if approved else "pending",
            bank_verification_status="verified" if approved else "pending",
            contract_available=False,
            preferred_supplier=False,
            last_reviewed_at=_now(),
            contact_person=contact_person,
            contact_email=contact_email,
            contact_phone=contact_phone,
            address=address,
            tax_id=tax_id,
            payment_terms=payment_terms,
            performance_rating=performance_rating,
        )
        self._vendors.append(vendor)
        return vendor

    def create_budget(
        self,
        *,
        department_id: str,
        category: str,
        allocated_amount: float,
        currency: str = "INR",
        period: str = "FY2026",
        budget_id: str | None = None,
    ) -> Budget:
        if allocated_amount <= 0:
            raise ValueError("Budget allocated amount must be positive.")
        bid = budget_id or self._next_seq_id("BUD", [b.budget_id for b in self._budgets])
        if self.get_budget_by_id(bid) is not None:
            raise ValueError(f"Budget {bid} already exists.")
        budget = Budget(
            budget_id=bid,
            department_id=department_id,
            category=category,
            period=period,
            allocated_amount=allocated_amount,
            committed_amount=0.0,
            available_amount=allocated_amount,
            currency=currency,
        )
        self._budgets.append(budget)
        return budget

    def create_inventory_item(
        self,
        *,
        name: str,
        category: str,
        sku: str | None = None,
        unit: str = "unit",
        unit_cost: float = 0.0,
        current_stock: float = 0.0,
    ) -> InventoryItem:
        if not name.strip():
            raise ValueError("Inventory item name is required.")
        item_sku = sku or self._next_seq_id("ITEM", [i.sku for i in self._inventory_items], width=4)
        if self.get_inventory_item(item_sku) is not None:
            raise ValueError(f"Inventory item {item_sku} already exists.")
        item = InventoryItem(
            sku=item_sku,
            name=name,
            category=category,
            unit=unit,
            unit_cost=unit_cost,
            current_stock=current_stock,
        )
        self._inventory_items.append(item)
        return item

    def provision_organization(
        self,
        *,
        organization: dict | None = None,
        vendors: list[dict] | None = None,
        budgets: list[dict] | None = None,
        inventory_items: list[dict] | None = None,
    ) -> dict:
        """Stand up a new operator's procurement world in one call (idempotent).

        Creates vendors, budgets, and inventory items via the same create methods
        an operator would call (so persistence applies in every backend). An entry
        whose explicit id/sku already exists is skipped, so re-running is safe.
        """
        created: dict[str, list[str]] = {"vendors": [], "budgets": [], "inventory_items": []}
        skipped: dict[str, list[str]] = {"vendors": [], "budgets": [], "inventory_items": []}

        for spec in vendors or []:
            existing = spec.get("vendor_id")
            if existing and self.get_vendor(existing) is not None:
                skipped["vendors"].append(existing)
                continue
            created["vendors"].append(self.create_vendor(**spec).vendor_id)

        for spec in budgets or []:
            existing = spec.get("budget_id")
            if existing and self.get_budget_by_id(existing) is not None:
                skipped["budgets"].append(existing)
                continue
            created["budgets"].append(self.create_budget(**spec).budget_id)

        for spec in inventory_items or []:
            existing = spec.get("sku")
            if existing and self.get_inventory_item(existing) is not None:
                skipped["inventory_items"].append(existing)
                continue
            created["inventory_items"].append(self.create_inventory_item(**spec).sku)

        return {
            "organization": organization or {},
            "created": created,
            "skipped": skipped,
            "status": self.onboarding_status(),
        }

    def onboarding_status(self) -> dict:
        """Readiness checklist for a new operator (what is set up, what is missing)."""
        approved_vendors = [v for v in self._vendors if v.vendor_status == "approved"]
        checklist = {
            "has_vendors": len(self._vendors) > 0,
            "has_approved_vendor": len(approved_vendors) > 0,
            "has_budget": len(self._budgets) > 0,
            "has_inventory": len(self._inventory_items) > 0,
            "has_policies": len(self.list_policies()) > 0,
        }
        next_steps = [
            label
            for ready, label in (
                (checklist["has_vendors"], "Add at least one vendor."),
                (checklist["has_approved_vendor"], "Approve a vendor so it can be used on a purchase order."),
                (checklist["has_budget"], "Create a budget for a department/category."),
                (checklist["has_inventory"], "Add inventory items (SKUs) you stock."),
            )
            if not ready
        ]
        return {
            "ready": all(checklist.values()),
            "checklist": checklist,
            "counts": {
                "vendors": len(self._vendors),
                "approved_vendors": len(approved_vendors),
                "budgets": len(self._budgets),
                "inventory_items": len(self._inventory_items),
                "policies": len(self.list_policies()),
            },
            "next_steps": next_steps,
        }

    def list_goods_receipts(self) -> list[GoodsReceipt]:
        return list(self._goods_receipts)

    def get_goods_receipt(self, receipt_id: str) -> GoodsReceipt | None:
        return next((r for r in self._goods_receipts if r.receipt_id == receipt_id), None)

    def list_goods_receipts_by_po(self, purchase_order_id: str) -> list[GoodsReceipt]:
        return [r for r in self._goods_receipts if r.purchase_order_id == purchase_order_id]

    def create_goods_receipt(
        self,
        purchase_order_id: str,
        lines: list[dict],
        received_by: str,
        *,
        status: str = "received",
        notes: str = "",
    ) -> GoodsReceipt:
        purchase_order = next((p for p in self._purchase_orders if p.purchase_order_id == purchase_order_id), None)
        if purchase_order is None:
            raise ValueError(f"Purchase order {purchase_order_id} was not found.")
        if not lines:
            raise ValueError("A goods receipt requires at least one line.")
        receipt_lines = [GoodsReceiptLine.model_validate(line) for line in lines]
        receipt = GoodsReceipt(
            receipt_id=f"GRN-{len(self._goods_receipts) + 1:04d}",
            purchase_order_id=purchase_order_id,
            vendor_id=purchase_order.vendor_id,
            received_by=received_by,
            received_at=_now(),
            status=status,
            lines=receipt_lines,
            notes=notes,
        )
        self._goods_receipts.append(receipt)
        # Inventory linkage: receiving goods increases stock for mapped SKUs.
        for line in receipt_lines:
            if line.sku and self.get_inventory_item(line.sku) is not None:
                self._adjust_stock(line.sku, line.quantity)
        return receipt

    def list_invoices(self) -> list[Invoice]:
        return list(self._invoices)

    def get_invoice(self, invoice_id: str) -> Invoice | None:
        return next((i for i in self._invoices if i.invoice_id == invoice_id), None)

    def list_invoices_by_po(self, purchase_order_id: str) -> list[Invoice]:
        return [i for i in self._invoices if i.purchase_order_id == purchase_order_id]

    def _replace_invoice(self, invoice: Invoice) -> None:
        for index, existing in enumerate(self._invoices):
            if existing.invoice_id == invoice.invoice_id:
                self._invoices[index] = invoice
                return

    def create_invoice(
        self,
        purchase_order_id: str,
        invoice_number: str,
        amount: float,
        due_date: str,
        *,
        lines: list[dict] | None = None,
        invoice_date: str | None = None,
        currency: str = "INR",
    ) -> Invoice:
        purchase_order = next((p for p in self._purchase_orders if p.purchase_order_id == purchase_order_id), None)
        if purchase_order is None:
            raise ValueError(f"Purchase order {purchase_order_id} was not found.")
        if not invoice_number.strip():
            raise ValueError("Invoice number is required.")
        invoice = Invoice(
            invoice_id=f"INV-{len(self._invoices) + 1:04d}",
            invoice_number=invoice_number,
            purchase_order_id=purchase_order_id,
            vendor_id=purchase_order.vendor_id,
            invoice_date=invoice_date or _now(),
            due_date=due_date,
            amount=amount,
            currency=currency,
            status="received",
            payment_status="pending",
            lines=[InvoiceLine.model_validate(line) for line in (lines or [])],
            created_at=_now(),
        )
        self._invoices.append(invoice)
        return invoice

    def match_invoice(self, invoice_id: str, *, amount_tolerance: float = 0.01) -> Invoice:
        """Three-way match: invoice vs purchase order vs goods receipt."""

        invoice = self.get_invoice(invoice_id)
        if invoice is None:
            raise ValueError(f"Invoice {invoice_id} was not found.")
        purchase_order = next(
            (p for p in self._purchase_orders if p.purchase_order_id == invoice.purchase_order_id), None
        )
        receipts = self.list_goods_receipts_by_po(invoice.purchase_order_id)
        po_amount = purchase_order.amount if purchase_order else 0.0
        amount_ok = purchase_order is not None and abs(invoice.amount - po_amount) <= max(amount_tolerance, po_amount * 0.02)
        received_ok = len(receipts) > 0
        matched = bool(purchase_order is not None and amount_ok and received_ok)
        match_result = {
            "purchase_order_found": purchase_order is not None,
            "invoice_amount": invoice.amount,
            "purchase_order_amount": po_amount,
            "amount_matches": amount_ok,
            "goods_receipt_found": received_ok,
            "goods_receipt_ids": [r.receipt_id for r in receipts],
        }
        updated = invoice.model_copy(update={"status": "matched" if matched else "mismatched", "match_result": match_result})
        self._replace_invoice(updated)
        return updated

    def approve_invoice(self, invoice_id: str) -> Invoice:
        invoice = self.get_invoice(invoice_id)
        if invoice is None:
            raise ValueError(f"Invoice {invoice_id} was not found.")
        if invoice.status != "matched":
            raise ValueError("Only matched invoices can be approved for payment.")
        updated = invoice.model_copy(update={"status": "approved", "payment_status": "approved"})
        self._replace_invoice(updated)
        return updated

    def record_invoice_payment(self, invoice_id: str, amount: float) -> Invoice:
        invoice = self.get_invoice(invoice_id)
        if invoice is None:
            raise ValueError(f"Invoice {invoice_id} was not found.")
        if invoice.payment_status not in ("approved", "partially_paid"):
            raise ValueError("Only approved invoices can be paid.")
        if amount <= 0:
            raise ValueError("Payment amount must be positive.")
        paid = invoice.paid_amount + amount
        payment_status = "paid" if paid + 1e-6 >= invoice.amount else "partially_paid"
        updated = invoice.model_copy(update={"paid_amount": min(paid, invoice.amount), "payment_status": payment_status})
        self._replace_invoice(updated)
        return updated

    # --- Phase 32.3: RFQ / quotation comparison ---

    def list_rfqs(self) -> list[RFQ]:
        return list(self._rfqs)

    def get_rfq(self, rfq_id: str) -> RFQ | None:
        return next((r for r in self._rfqs if r.rfq_id == rfq_id), None)

    def _replace_rfq(self, rfq: RFQ) -> None:
        for index, existing in enumerate(self._rfqs):
            if existing.rfq_id == rfq.rfq_id:
                self._rfqs[index] = rfq
                return

    def list_quotations(self) -> list[Quotation]:
        return list(self._quotations)

    def list_quotations_by_rfq(self, rfq_id: str) -> list[Quotation]:
        return [q for q in self._quotations if q.rfq_id == rfq_id]

    def get_quotation(self, quotation_id: str) -> Quotation | None:
        return next((q for q in self._quotations if q.quotation_id == quotation_id), None)

    def create_rfq(self, item_description: str, category: str, quantity: float, vendor_ids: list[str], requested_by: str) -> RFQ:
        if not item_description.strip():
            raise ValueError("RFQ item description is required.")
        rfq = RFQ(
            rfq_id=f"RFQ-{len(self._rfqs) + 1:04d}",
            item_description=item_description,
            category=category,
            quantity=quantity,
            requested_by=requested_by,
            vendor_ids=list(vendor_ids),
            status="open",
            created_at=_now(),
        )
        self._rfqs.append(rfq)
        return rfq

    def submit_quotation(self, rfq_id: str, vendor_id: str, unit_price: float, delivery_days: int, payment_terms: str = "Net 30", notes: str = "") -> Quotation:
        rfq = self.get_rfq(rfq_id)
        if rfq is None:
            raise ValueError(f"RFQ {rfq_id} was not found.")
        if rfq.status in ("awarded", "closed"):
            raise ValueError(f"RFQ {rfq_id} is {rfq.status} and cannot accept new quotations.")
        quotation = Quotation(
            quotation_id=f"QUO-{len(self._quotations) + 1:04d}",
            rfq_id=rfq_id,
            vendor_id=vendor_id,
            unit_price=unit_price,
            total_price=unit_price * rfq.quantity,
            delivery_days=delivery_days,
            payment_terms=payment_terms,
            notes=notes,
            status="submitted",
            created_at=_now(),
        )
        self._quotations.append(quotation)
        if rfq.status == "open":
            self._replace_rfq(rfq.model_copy(update={"status": "quoted"}))
        return quotation

    def compare_quotations(self, rfq_id: str) -> dict:
        """Rank quotations by price, delivery time, and vendor performance; recommend the best."""

        rfq = self.get_rfq(rfq_id)
        if rfq is None:
            raise ValueError(f"RFQ {rfq_id} was not found.")
        quotations = self.list_quotations_by_rfq(rfq_id)
        if not quotations:
            return {"rfq_id": rfq_id, "quotations": [], "recommended_quotation_id": None}
        min_price = min(q.total_price for q in quotations) or 1.0
        min_delivery = min(q.delivery_days for q in quotations if q.delivery_days > 0) if any(q.delivery_days > 0 for q in quotations) else 1
        rows = []
        for q in quotations:
            vendor = self.get_vendor(q.vendor_id)
            price_score = (min_price / q.total_price) if q.total_price else 1.0
            delivery_score = (min_delivery / q.delivery_days) if q.delivery_days else 1.0
            rating_score = (vendor.performance_rating / 5.0) if vendor else 0.0
            score = round(0.5 * price_score + 0.25 * delivery_score + 0.25 * rating_score, 4)
            rows.append({
                "quotation_id": q.quotation_id,
                "vendor_id": q.vendor_id,
                "vendor_name": vendor.vendor_name if vendor else q.vendor_id,
                "unit_price": q.unit_price,
                "total_price": q.total_price,
                "delivery_days": q.delivery_days,
                "payment_terms": q.payment_terms,
                "vendor_rating": vendor.performance_rating if vendor else None,
                "score": score,
            })
        rows.sort(key=lambda r: r["score"], reverse=True)
        return {"rfq_id": rfq_id, "quantity": rfq.quantity, "quotations": rows, "recommended_quotation_id": rows[0]["quotation_id"]}

    def award_rfq(self, rfq_id: str, quotation_id: str) -> RFQ:
        rfq = self.get_rfq(rfq_id)
        if rfq is None:
            raise ValueError(f"RFQ {rfq_id} was not found.")
        quotation = self.get_quotation(quotation_id)
        if quotation is None or quotation.rfq_id != rfq_id:
            raise ValueError(f"Quotation {quotation_id} does not belong to RFQ {rfq_id}.")
        for index, q in enumerate(self._quotations):
            if q.rfq_id == rfq_id:
                self._quotations[index] = q.model_copy(update={"status": "awarded" if q.quotation_id == quotation_id else "rejected"})
        updated = rfq.model_copy(update={"status": "awarded", "awarded_quotation_id": quotation_id})
        self._replace_rfq(updated)
        return updated

    # --- Phase 32.4: dashboard, alerts, purchase history ---

    def _invoice_overdue(self, invoice) -> bool:
        if invoice.payment_status == "paid" or not invoice.due_date:
            return False
        try:
            from datetime import date
            return date.fromisoformat(invoice.due_date[:10]) < date.today()
        except (ValueError, TypeError):
            return False

    def dashboard_summary(self) -> dict:
        vendor_spend: dict[str, float] = {}
        for po in self._purchase_orders:
            vendor_spend[po.vendor_id] = vendor_spend.get(po.vendor_id, 0.0) + po.amount
        top_vendors = [
            {
                "vendor_id": vid,
                "vendor_name": (self.get_vendor(vid).vendor_name if self.get_vendor(vid) else vid),
                "total_po_value": round(amount, 2),
            }
            for vid, amount in sorted(vendor_spend.items(), key=lambda kv: -kv[1])[:5]
        ]
        return {
            "pending_approvals": sum(1 for a in self._approvals if a.approval_status == "pending"),
            "open_purchase_orders": sum(
                1 for p in self._purchase_orders if p.status in ("draft", "pending_approval", "approved", "issued")
            ),
            "open_rfqs": sum(1 for r in self._rfqs if r.status in ("open", "quoted")),
            "total_paid_spend": round(sum(i.paid_amount for i in self._invoices), 2),
            "outstanding_invoices": sum(1 for i in self._invoices if i.payment_status != "paid"),
            "overdue_invoices": [i.invoice_id for i in self._invoices if self._invoice_overdue(i)],
            "out_of_stock_items": [it.sku for it in self._inventory_items if it.current_stock <= 0],
            "blocked_actions": len(self.list_blocked_actions()),
            "top_vendors": top_vendors,
        }

    def list_alerts(self) -> list[dict]:
        alerts: list[dict] = []
        for a in self._approvals:
            if a.approval_status == "pending":
                alerts.append({"type": "approval_pending", "severity": "warning",
                               "message": f"Approval {a.approval_id} pending for {a.object_type} {a.object_id}",
                               "object_ref": a.approval_id})
        for invoice in self._invoices:
            if self._invoice_overdue(invoice):
                alerts.append({"type": "payment_overdue", "severity": "critical",
                               "message": f"Invoice {invoice.invoice_id} ({invoice.invoice_number}) is overdue",
                               "object_ref": invoice.invoice_id})
            elif invoice.payment_status in ("pending", "approved"):
                alerts.append({"type": "invoice_pending", "severity": "info",
                               "message": f"Invoice {invoice.invoice_id} pending payment",
                               "object_ref": invoice.invoice_id})
        for item in self._inventory_items:
            if item.current_stock <= 0:
                alerts.append({"type": "out_of_stock", "severity": "warning",
                               "message": f"{item.name} ({item.sku}) is out of stock",
                               "object_ref": item.sku})
        for blocked in self.list_blocked_actions():
            if getattr(blocked, "review_status", getattr(blocked, "status", "")) in ("blocked", "open", "under_review"):
                alerts.append({"type": "blocked_action", "severity": "warning",
                               "message": f"Blocked action {blocked.blocked_action_id} needs review",
                               "object_ref": blocked.blocked_action_id})
        return alerts

    def search_purchase_history(self, query: str = "", vendor_id: str = "", status: str = "") -> list[dict]:
        query_lower = query.lower().strip()
        rows: list[dict] = []
        for po in self._purchase_orders:
            if vendor_id and po.vendor_id != vendor_id:
                continue
            if status and po.status != status:
                continue
            vendor = self.get_vendor(po.vendor_id)
            vendor_name = vendor.vendor_name if vendor else po.vendor_id
            haystack = f"{po.purchase_order_id} {po.purchase_requisition_id} {po.vendor_id} {vendor_name}".lower()
            if query_lower and query_lower not in haystack:
                continue
            receipts = self.list_goods_receipts_by_po(po.purchase_order_id)
            invoices = self.list_invoices_by_po(po.purchase_order_id)
            rows.append({
                "purchase_order_id": po.purchase_order_id,
                "purchase_requisition_id": po.purchase_requisition_id,
                "vendor_id": po.vendor_id,
                "vendor_name": vendor_name,
                "amount": po.amount,
                "currency": po.currency,
                "status": po.status,
                "received": len(receipts) > 0,
                "invoice_status": invoices[-1].status if invoices else None,
                "payment_status": invoices[-1].payment_status if invoices else None,
            })
        return rows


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


DEFAULT_REPOSITORY = ProcurementOpsRepository()
