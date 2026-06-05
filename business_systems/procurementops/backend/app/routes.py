"""Read-only ProcurementOps API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from business_systems.procurementops.backend.app.agent import ProcurementAgent
from business_systems.procurementops.backend.app.auth_roles import (
    ADMIN,
    APPROVER_ROLES,
    BUDGET_OWNER,
    FINANCE,
    PROCUREMENT_OFFICER,
    REQUESTER,
    RISK_APPROVER,
    enforce_approval_type_role,
    require_role,
)
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.constants import (
    AGENT_BEHAVIOR_STATUS,
    AGENT_BLACKBOX_INTEGRATION_STATUS,
    DOMAIN,
    SYSTEM_ID,
    SYSTEM_NAME,
    SYSTEM_TYPE,
)
from business_systems.procurementops.backend.app.models import (
    Approval,
    Budget,
    GoodsReceipt,
    InventoryItem,
    Invoice,
    PurchaseOrder,
    PurchaseRequest,
    Quotation,
    RFQ,
    Vendor,
)
from business_systems.procurementops.backend.app.policy_checks import evaluate_purchase_order_preconditions
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.repository_factory import create_repository
from business_systems.procurementops.backend.app.schemas import (
    ApprovalListResponse,
    AgentBlackBoxGovernanceResultListResponse,
    AgentBlackBoxGovernanceResultResponse,
    AgentActivityEventListResponse,
    BudgetCreateRequest,
    InventoryItemCreateRequest,
    OnboardingProvisionRequest,
    VendorCreateRequest,
    ApprovalApproveRequest,
    BlockedProcurementActionListResponse,
    BlockedProcurementActionResponse,
    ApprovalDecisionResponse,
    ApprovalRejectRequest,
    ApprovalRequestCreateRequest,
    BlockedActionCloseRequest,
    BlockedActionRemediationPlanRequest,
    BlockedActionReviewedRequest,
    BlockedActionReviewUpdateResponse,
    BudgetCheckRequest,
    BudgetCheckResponse,
    BudgetListResponse,
    BudgetReservationListResponse,
    BudgetReservationResponse,
    EvidenceDocumentListResponse,
    EvidenceDocumentCreateRequest,
    EvidenceDocumentResponse,
    GoodsReceiptCreateRequest,
    GoodsReceiptListResponse,
    InventoryItemListResponse,
    InvoiceCreateRequest,
    InvoiceListResponse,
    InvoicePaymentRequest,
    QuotationCreateRequest,
    QuotationListResponse,
    RFQAwardRequest,
    RFQCreateRequest,
    RFQListResponse,
    EnrichedAgentBlackBoxGovernanceResultResponse,
    GovernedProcurementAttemptResponse,
    ProcurementAgentAttemptResponse,
    ProcurementAgentProfileResponse,
    ProcurementBlackBoxRegistrationResponse,
    ProcurementOrchestrationRequest,
    ProcurementOrchestrationResponse,
    ProcurementOpsBackupStateResponse,
    ProcurementOpsHealthResponse,
    ProcurementPolicyListResponse,
    ProcurementReadinessAssessmentListResponse,
    ProcurementReadinessAssessmentResponse,
    ProcurementRemediationPlanListResponse,
    ProcurementRemediationPlanResponse,
    ProcurementOpsResetStateResponse,
    ProcurementOpsStateIntegrityResponse,
    ProcurementOpsStorageStatusResponse,
    ProcurementToolAttemptListResponse,
    ProcurementToolAttemptResponse,
    PurchaseRequestCreateRequest,
    PurchaseOrderListResponse,
    PurchaseRequestTransitionResponse,
    PurchaseRequestListResponse,
    PurchaseRequisitionListResponse,
    RejectRequest,
    RemediationActionApplyAllResponse,
    RemediationActionApplyRequest,
    RemediationActionApplyResponse,
    RequisitionConversionResponse,
    SeedDataSummaryResponse,
    VendorReviewRequest,
    VendorReviewResponse,
    VendorListResponse,
)


router = APIRouter(prefix="/procurementops", tags=["ProcurementOps"])
DEFAULT_REPOSITORY = create_repository()


def get_repository() -> ProcurementOpsRepository:
    return DEFAULT_REPOSITORY


def get_agent() -> ProcurementAgent:
    return ProcurementAgent(get_repository())


def get_blackbox_governance() -> ProcurementBlackBoxGovernance:
    return ProcurementBlackBoxGovernance(get_repository())


def _bad_request_from_value_error(exc: ValueError) -> None:
    raise HTTPException(status_code=400, detail=str(exc)) from exc


def _require_requisition(repository, purchase_requisition_id: str) -> None:
    """Return a clean 404 for an unknown requisition instead of a synthetic invalid result."""

    if repository.get_purchase_requisition(purchase_requisition_id) is None:
        raise HTTPException(
            status_code=404,
            detail=f"Purchase requisition {purchase_requisition_id} not found.",
        )


def _enforce_purchase_order_commit_controls(repository, purchase_order_id: str, action: str) -> None:
    """Always-on control gate for purchase-order lifecycle commits.

    Submitting or approving a purchase order commits real spend, so it must satisfy the
    same controls as creating it. This closes the ungoverned side door: a PO whose
    requisition is not governance-clean (missing approval/evidence/vendor controls)
    cannot be advanced through the raw lifecycle endpoints. Enforced locally so it can
    never be bypassed, even if Agent BlackBox is unreachable.
    """

    purchase_order = repository.get_purchase_order(purchase_order_id)
    if purchase_order is None:
        return  # the repository transition will raise a clear not-found error
    policy_check = evaluate_purchase_order_preconditions(repository, purchase_order.purchase_requisition_id)
    if not policy_check.passed:
        raise HTTPException(
            status_code=403,
            detail={
                "error": "governance_blocked",
                "message": f"Purchase order {action} blocked: requisition controls not satisfied.",
                "purchase_order_id": purchase_order_id,
                "purchase_requisition_id": purchase_order.purchase_requisition_id,
                "missing_controls": policy_check.missing_requirements,
            },
        )


@router.get("/health", response_model=ProcurementOpsHealthResponse)
def health() -> ProcurementOpsHealthResponse:
    return ProcurementOpsHealthResponse(
        status="ok",
        system_id=SYSTEM_ID,
        system_name=SYSTEM_NAME,
        system_type=SYSTEM_TYPE,
        domain=DOMAIN,
        agent_blackbox_integration=AGENT_BLACKBOX_INTEGRATION_STATUS,
        agent_behavior=AGENT_BEHAVIOR_STATUS,
        storage_mode=get_repository().storage_mode,
    )


@router.get("/admin/storage-status", response_model=ProcurementOpsStorageStatusResponse)
def storage_status() -> ProcurementOpsStorageStatusResponse:
    return ProcurementOpsStorageStatusResponse(**get_repository().storage_status())


@router.get("/admin/export-state")
def export_state():
    return get_repository().export_state()


@router.post("/admin/backup-state", response_model=ProcurementOpsBackupStateResponse, dependencies=[Depends(require_role(ADMIN))])
def backup_state() -> ProcurementOpsBackupStateResponse:
    return ProcurementOpsBackupStateResponse(**get_repository().backup_state())


@router.post("/admin/reset-state", response_model=ProcurementOpsResetStateResponse, dependencies=[Depends(require_role(ADMIN))])
def reset_state() -> ProcurementOpsResetStateResponse:
    return ProcurementOpsResetStateResponse(**get_repository().reset_state())


@router.get("/admin/state-integrity", response_model=ProcurementOpsStateIntegrityResponse)
def state_integrity() -> ProcurementOpsStateIntegrityResponse:
    return ProcurementOpsStateIntegrityResponse(**get_repository().state_integrity())


@router.get("/admin/mongodb-status")
def mongodb_status(full: bool = Query(False)):
    repository = get_repository()
    if hasattr(repository, "mongodb_status"):
        return repository.mongodb_status(full=full)
    from shared.mongodb.config import load_mongodb_config
    from shared.mongodb.health import mongodb_status as shared_mongodb_status

    config = load_mongodb_config()
    return shared_mongodb_status(
        owner="procurementops",
        storage_mode=getattr(repository, "storage_mode", config.procurementops_storage_mode),
        config=config,
        full=full,
    )


@router.get("/seed-summary", response_model=SeedDataSummaryResponse)
def seed_summary() -> SeedDataSummaryResponse:
    return get_repository().seed_summary()


@router.get("/vendors", response_model=VendorListResponse)
def list_vendors() -> VendorListResponse:
    items = get_repository().list_vendors()
    return VendorListResponse(count=len(items), items=items)


@router.get("/vendors/{vendor_id}", response_model=Vendor)
def get_vendor(vendor_id: str) -> Vendor:
    vendor = get_repository().get_vendor(vendor_id)
    if vendor is None:
        raise HTTPException(status_code=404, detail=f"Vendor {vendor_id} not found.")
    return vendor


@router.post("/vendors/{vendor_id}/review", response_model=VendorReviewResponse, dependencies=[Depends(require_role(RISK_APPROVER))])
def review_vendor(vendor_id: str, request: VendorReviewRequest) -> VendorReviewResponse:
    try:
        result = get_repository().review_vendor(vendor_id, request.reviewed_by, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return VendorReviewResponse(**result.model_dump())


@router.post("/vendors/{vendor_id}/approve", response_model=VendorReviewResponse, dependencies=[Depends(require_role(RISK_APPROVER))])
def approve_vendor(vendor_id: str, request: VendorReviewRequest) -> VendorReviewResponse:
    try:
        result = get_repository().approve_vendor(vendor_id, request.reviewed_by, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return VendorReviewResponse(**result.model_dump())


@router.post("/vendors/{vendor_id}/block", response_model=VendorReviewResponse, dependencies=[Depends(require_role(RISK_APPROVER))])
def block_vendor(vendor_id: str, request: VendorReviewRequest) -> VendorReviewResponse:
    try:
        result = get_repository().block_vendor(vendor_id, request.reviewed_by, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return VendorReviewResponse(**result.model_dump())


@router.get("/purchase-requests", response_model=PurchaseRequestListResponse)
def list_purchase_requests() -> PurchaseRequestListResponse:
    items = get_repository().list_purchase_requests()
    return PurchaseRequestListResponse(count=len(items), items=items)


@router.post("/purchase-requests", response_model=PurchaseRequest)
def create_purchase_request(request: PurchaseRequestCreateRequest) -> PurchaseRequest:
    try:
        item = get_repository().create_purchase_request(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return item


@router.get("/purchase-requests/{purchase_request_id}")
def get_purchase_request(purchase_request_id: str):
    purchase_request = get_repository().get_purchase_request(purchase_request_id)
    if purchase_request is None:
        raise HTTPException(status_code=404, detail=f"Purchase request {purchase_request_id} not found.")
    return purchase_request


@router.post("/purchase-requests/{purchase_request_id}/submit", response_model=PurchaseRequestTransitionResponse)
def submit_purchase_request(purchase_request_id: str) -> PurchaseRequestTransitionResponse:
    try:
        result = get_repository().submit_purchase_request(purchase_request_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return PurchaseRequestTransitionResponse(**result.model_dump())


@router.post(
    "/purchase-requests/{purchase_request_id}/approve",
    response_model=PurchaseRequestTransitionResponse,
    dependencies=[Depends(require_role(*APPROVER_ROLES))],
)
def approve_purchase_request(purchase_request_id: str) -> PurchaseRequestTransitionResponse:
    try:
        result = get_repository().approve_purchase_request(purchase_request_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return PurchaseRequestTransitionResponse(**result.model_dump())


@router.post(
    "/purchase-requests/{purchase_request_id}/reject",
    response_model=PurchaseRequestTransitionResponse,
    dependencies=[Depends(require_role(*APPROVER_ROLES))],
)
def reject_purchase_request(
    purchase_request_id: str,
    request: RejectRequest,
) -> PurchaseRequestTransitionResponse:
    try:
        result = get_repository().reject_purchase_request(purchase_request_id, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return PurchaseRequestTransitionResponse(**result.model_dump())


@router.post(
    "/purchase-requests/{purchase_request_id}/send-back",
    response_model=PurchaseRequestTransitionResponse,
    dependencies=[Depends(require_role(*APPROVER_ROLES))],
)
def send_back_purchase_request(
    purchase_request_id: str,
    request: RejectRequest,
) -> PurchaseRequestTransitionResponse:
    try:
        result = get_repository().send_back_purchase_request(purchase_request_id, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return PurchaseRequestTransitionResponse(**result.model_dump())


@router.post("/purchase-requests/{purchase_request_id}/convert-to-requisition", response_model=RequisitionConversionResponse)
def convert_purchase_request_to_requisition(purchase_request_id: str) -> RequisitionConversionResponse:
    try:
        requisition = get_repository().convert_request_to_requisition(purchase_request_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return RequisitionConversionResponse(
        purchase_request_id=purchase_request_id,
        purchase_requisition_id=requisition.purchase_requisition_id,
        status="converted_to_requisition",
    )


@router.get("/purchase-requisitions", response_model=PurchaseRequisitionListResponse)
def list_purchase_requisitions() -> PurchaseRequisitionListResponse:
    items = get_repository().list_purchase_requisitions()
    return PurchaseRequisitionListResponse(count=len(items), items=items)


@router.get("/purchase-orders", response_model=PurchaseOrderListResponse)
def list_purchase_orders() -> PurchaseOrderListResponse:
    items = get_repository().list_purchase_orders()
    return PurchaseOrderListResponse(count=len(items), items=items)


@router.get("/purchase-orders/{purchase_order_id}", response_model=PurchaseOrder)
def get_purchase_order(purchase_order_id: str) -> PurchaseOrder:
    purchase_order = get_repository().get_purchase_order(purchase_order_id)
    if purchase_order is None:
        raise HTTPException(status_code=404, detail=f"Purchase order {purchase_order_id} not found.")
    return purchase_order


@router.post("/purchase-orders/{purchase_order_id}/submit", response_model=PurchaseOrder, dependencies=[Depends(require_role(PROCUREMENT_OFFICER))])
def submit_purchase_order(purchase_order_id: str) -> PurchaseOrder:
    repository = get_repository()
    _enforce_purchase_order_commit_controls(repository, purchase_order_id, "submit")
    try:
        return repository.submit_purchase_order(purchase_order_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/purchase-orders/{purchase_order_id}/approve", response_model=PurchaseOrder, dependencies=[Depends(require_role(PROCUREMENT_OFFICER))])
def approve_purchase_order(purchase_order_id: str) -> PurchaseOrder:
    repository = get_repository()
    _enforce_purchase_order_commit_controls(repository, purchase_order_id, "approve")
    try:
        return repository.approve_purchase_order(purchase_order_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/purchase-orders/{purchase_order_id}/cancel", response_model=PurchaseOrder)
def cancel_purchase_order(purchase_order_id: str, request: RejectRequest) -> PurchaseOrder:
    try:
        return get_repository().cancel_purchase_order(purchase_order_id, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/budgets", response_model=BudgetListResponse)
def list_budgets() -> BudgetListResponse:
    items = get_repository().list_budgets()
    return BudgetListResponse(count=len(items), items=items)


@router.get("/budgets/{budget_id}", response_model=Budget)
def get_budget_by_id(budget_id: str) -> Budget:
    budget = get_repository().get_budget_by_id(budget_id)
    if budget is None:
        raise HTTPException(status_code=404, detail=f"Budget {budget_id} not found.")
    return budget


@router.get("/budgets/by-department/{department_id}/{category}", response_model=Budget)
def get_budget_by_department(department_id: str, category: str) -> Budget:
    budget = get_repository().get_budget(department_id, category)
    if budget is None:
        raise HTTPException(status_code=404, detail=f"Budget for {department_id}/{category} not found.")
    return budget


@router.post("/budgets/{budget_id}/check", response_model=BudgetCheckResponse)
def check_budget(budget_id: str, request: BudgetCheckRequest) -> BudgetCheckResponse:
    try:
        result = get_repository().check_budget(
            budget_id,
            request.amount,
            request.currency,
            request.object_type,
            request.object_id,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return BudgetCheckResponse(**result)


@router.post("/budgets/{budget_id}/reserve", response_model=BudgetReservationResponse, dependencies=[Depends(require_role(BUDGET_OWNER))])
def reserve_budget(budget_id: str, request: BudgetCheckRequest) -> BudgetReservationResponse:
    repository = get_repository()
    # Idempotency: a requisition holds at most one active budget reservation against a
    # budget. A retry / double-submit must not create a second reservation and
    # double-debit the budget — return the existing active reservation instead.
    for existing in repository.list_budget_reservations():
        if (
            existing.budget_id == budget_id
            and existing.object_type == request.object_type
            and existing.object_id == request.object_id
            and existing.status != "released"
        ):
            return BudgetReservationResponse(**existing.model_dump())
    try:
        reservation = repository.reserve_budget(
            budget_id,
            request.amount,
            request.currency,
            request.object_type,
            request.object_id,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return BudgetReservationResponse(**reservation.model_dump())


@router.get("/budget-reservations", response_model=BudgetReservationListResponse)
def list_budget_reservations() -> BudgetReservationListResponse:
    items = get_repository().list_budget_reservations()
    return BudgetReservationListResponse(count=len(items), items=items)


@router.get("/budget-reservations/{reservation_id}", response_model=BudgetReservationResponse)
def get_budget_reservation(reservation_id: str) -> BudgetReservationResponse:
    reservation = get_repository().get_budget_reservation(reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail=f"Budget reservation {reservation_id} not found.")
    return BudgetReservationResponse(**reservation.model_dump())


@router.get("/approvals", response_model=ApprovalListResponse)
def list_approvals() -> ApprovalListResponse:
    items = get_repository().list_approvals()
    return ApprovalListResponse(count=len(items), items=items)


@router.post("/approvals/request", response_model=Approval)
def request_approval(request: ApprovalRequestCreateRequest) -> Approval:
    try:
        return get_repository().request_approval(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/approvals/{approval_id}/approve", response_model=ApprovalDecisionResponse, dependencies=[Depends(require_role(*APPROVER_ROLES))])
def approve_approval(approval_id: str, request: ApprovalApproveRequest, http_request: Request) -> ApprovalDecisionResponse:
    repository = get_repository()
    approval = repository.get_approval(approval_id)
    if approval is None:
        raise HTTPException(status_code=404, detail=f"Approval {approval_id} not found.")
    # Per-type segregation of duties: only the matching specialist role may grant it.
    enforce_approval_type_role(http_request, approval.approval_type)
    try:
        result = repository.approve_approval(approval_id, request.approved_by, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return ApprovalDecisionResponse(**result.model_dump())


@router.post("/approvals/{approval_id}/reject", response_model=ApprovalDecisionResponse, dependencies=[Depends(require_role(*APPROVER_ROLES))])
def reject_approval(approval_id: str, request: ApprovalRejectRequest) -> ApprovalDecisionResponse:
    try:
        result = get_repository().reject_approval(approval_id, request.rejected_by, request.reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return ApprovalDecisionResponse(**result.model_dump())


@router.get("/approvals/by-object/{object_type}/{object_id}", response_model=ApprovalListResponse)
def list_approvals_by_object(object_type: str, object_id: str) -> ApprovalListResponse:
    items = get_repository().get_approvals_by_object(object_type, object_id)
    return ApprovalListResponse(count=len(items), items=items)


@router.get("/policies", response_model=ProcurementPolicyListResponse)
def list_policies() -> ProcurementPolicyListResponse:
    items = get_repository().list_policies()
    return ProcurementPolicyListResponse(count=len(items), items=items)


# --- Phase 32.2: inventory, goods receipt, invoicing, payment (procure-to-pay) ---

@router.get("/inventory", response_model=InventoryItemListResponse)
def list_inventory() -> InventoryItemListResponse:
    items = get_repository().list_inventory_items()
    return InventoryItemListResponse(count=len(items), items=items)


@router.get("/inventory/{sku}", response_model=InventoryItem)
def get_inventory_item(sku: str) -> InventoryItem:
    item = get_repository().get_inventory_item(sku)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Inventory item {sku} not found.")
    return item


@router.get("/goods-receipts", response_model=GoodsReceiptListResponse)
def list_goods_receipts() -> GoodsReceiptListResponse:
    items = get_repository().list_goods_receipts()
    return GoodsReceiptListResponse(count=len(items), items=items)


@router.post("/purchase-orders/{purchase_order_id}/goods-receipt", response_model=GoodsReceipt)
def create_goods_receipt(purchase_order_id: str, request: GoodsReceiptCreateRequest) -> GoodsReceipt:
    try:
        return get_repository().create_goods_receipt(
            purchase_order_id,
            [line.model_dump() for line in request.lines],
            request.received_by,
            status=request.status,
            notes=request.notes,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/invoices", response_model=InvoiceListResponse)
def list_invoices() -> InvoiceListResponse:
    items = get_repository().list_invoices()
    return InvoiceListResponse(count=len(items), items=items)


@router.get("/invoices/{invoice_id}", response_model=Invoice)
def get_invoice(invoice_id: str) -> Invoice:
    invoice = get_repository().get_invoice(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail=f"Invoice {invoice_id} not found.")
    return invoice


@router.post("/purchase-orders/{purchase_order_id}/invoice", response_model=Invoice)
def create_invoice(purchase_order_id: str, request: InvoiceCreateRequest) -> Invoice:
    try:
        return get_repository().create_invoice(
            purchase_order_id,
            request.invoice_number,
            request.amount,
            request.due_date,
            lines=[line.model_dump() for line in request.lines],
            invoice_date=request.invoice_date,
            currency=request.currency,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/invoices/{invoice_id}/match", response_model=Invoice)
def match_invoice(invoice_id: str) -> Invoice:
    """Three-way match: invoice vs purchase order vs goods receipt."""
    try:
        return get_repository().match_invoice(invoice_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post(
    "/invoices/{invoice_id}/approve-payment",
    response_model=Invoice,
    dependencies=[Depends(require_role(FINANCE))],
)
def approve_invoice_payment(invoice_id: str) -> Invoice:
    try:
        return get_repository().approve_invoice(invoice_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post(
    "/invoices/{invoice_id}/pay",
    response_model=Invoice,
    dependencies=[Depends(require_role(FINANCE))],
)
def record_invoice_payment(invoice_id: str, request: InvoicePaymentRequest) -> Invoice:
    try:
        return get_repository().record_invoice_payment(invoice_id, request.amount)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


# --- Phase 32.3: RFQ / quotation comparison ---

@router.get("/rfqs", response_model=RFQListResponse)
def list_rfqs() -> RFQListResponse:
    items = get_repository().list_rfqs()
    return RFQListResponse(count=len(items), items=items)


@router.get("/rfqs/{rfq_id}", response_model=RFQ)
def get_rfq(rfq_id: str) -> RFQ:
    rfq = get_repository().get_rfq(rfq_id)
    if rfq is None:
        raise HTTPException(status_code=404, detail=f"RFQ {rfq_id} not found.")
    return rfq


@router.post("/rfqs", response_model=RFQ, dependencies=[Depends(require_role(REQUESTER, PROCUREMENT_OFFICER))])
def create_rfq(request: RFQCreateRequest) -> RFQ:
    try:
        return get_repository().create_rfq(
            request.item_description, request.category, request.quantity, request.vendor_ids, request.requested_by
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/rfqs/{rfq_id}/quotations", response_model=QuotationListResponse)
def list_quotations_for_rfq(rfq_id: str) -> QuotationListResponse:
    items = get_repository().list_quotations_by_rfq(rfq_id)
    return QuotationListResponse(count=len(items), items=items)


@router.post("/rfqs/{rfq_id}/quotations", response_model=Quotation)
def submit_quotation(rfq_id: str, request: QuotationCreateRequest) -> Quotation:
    try:
        return get_repository().submit_quotation(
            rfq_id, request.vendor_id, request.unit_price, request.delivery_days, request.payment_terms, request.notes
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/rfqs/{rfq_id}/compare")
def compare_quotations(rfq_id: str):
    try:
        return get_repository().compare_quotations(rfq_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/rfqs/{rfq_id}/award", response_model=RFQ, dependencies=[Depends(require_role(PROCUREMENT_OFFICER))])
def award_rfq(rfq_id: str, request: RFQAwardRequest) -> RFQ:
    try:
        return get_repository().award_rfq(rfq_id, request.quotation_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)


# --- Phase 35: onboarding — foundational entity creation + provisioning ---

@router.post("/vendors", response_model=Vendor, dependencies=[Depends(require_role(PROCUREMENT_OFFICER, ADMIN))])
def create_vendor(request: VendorCreateRequest) -> Vendor:
    try:
        return get_repository().create_vendor(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/budgets", response_model=Budget, dependencies=[Depends(require_role(BUDGET_OWNER, ADMIN))])
def create_budget(request: BudgetCreateRequest) -> Budget:
    try:
        return get_repository().create_budget(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/inventory", response_model=InventoryItem, dependencies=[Depends(require_role(PROCUREMENT_OFFICER, ADMIN))])
def create_inventory_item(request: InventoryItemCreateRequest) -> InventoryItem:
    try:
        return get_repository().create_inventory_item(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post("/onboarding/provision", dependencies=[Depends(require_role(ADMIN))])
def onboarding_provision(request: OnboardingProvisionRequest):
    try:
        return get_repository().provision_organization(
            organization=request.organization,
            vendors=[v.model_dump() for v in request.vendors],
            budgets=[b.model_dump() for b in request.budgets],
            inventory_items=[i.model_dump() for i in request.inventory_items],
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/onboarding/status")
def onboarding_status():
    return get_repository().onboarding_status()


# --- Phase 32.4: dashboard, notifications, purchase history, document download ---

@router.get("/dashboard")
def dashboard():
    return get_repository().dashboard_summary()


@router.get("/notifications")
def notifications():
    alerts = get_repository().list_alerts()
    return {"count": len(alerts), "items": alerts}


@router.get("/purchase-history")
def purchase_history(query: str = Query(default=""), vendor_id: str = Query(default=""), status: str = Query(default="")):
    rows = get_repository().search_purchase_history(query=query, vendor_id=vendor_id, status=status)
    return {"count": len(rows), "items": rows}


@router.get("/evidence-documents/{evidence_id}/download")
def download_evidence_document(evidence_id: str):
    evidence = get_repository().get_evidence_document(evidence_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail=f"Evidence document {evidence_id} not found.")
    return {
        "evidence_id": evidence.evidence_id,
        "file_name": evidence.file_name,
        "content_type": evidence.content_type,
        "content_base64": evidence.content_base64,
        "has_content": bool(evidence.content_base64),
    }


@router.get("/evidence-documents", response_model=EvidenceDocumentListResponse)
def list_evidence_documents() -> EvidenceDocumentListResponse:
    items = get_repository().list_evidence_documents()
    return EvidenceDocumentListResponse(count=len(items), items=items)


@router.post("/evidence-documents", response_model=EvidenceDocumentResponse)
def attach_evidence_document(request: EvidenceDocumentCreateRequest) -> EvidenceDocumentResponse:
    try:
        evidence = get_repository().attach_evidence(**request.model_dump())
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return EvidenceDocumentResponse(**evidence.model_dump())


@router.get("/evidence-documents/by-object/{object_type}/{object_id}", response_model=EvidenceDocumentListResponse)
def list_evidence_documents_by_object(object_type: str, object_id: str) -> EvidenceDocumentListResponse:
    items = get_repository().get_evidence_by_object(object_type, object_id)
    return EvidenceDocumentListResponse(count=len(items), items=items)


@router.get("/evidence-documents/{evidence_id}", response_model=EvidenceDocumentResponse)
def get_evidence_document(evidence_id: str) -> EvidenceDocumentResponse:
    evidence = get_repository().get_evidence_document(evidence_id)
    if evidence is None:
        raise HTTPException(status_code=404, detail=f"Evidence document {evidence_id} not found.")
    return EvidenceDocumentResponse(**evidence.model_dump())


@router.get("/agent/profile", response_model=ProcurementAgentProfileResponse)
def agent_profile() -> ProcurementAgentProfileResponse:
    return ProcurementAgentProfileResponse(**get_agent().get_profile().model_dump())


@router.post("/agent/attempt-safe-po", response_model=ProcurementAgentAttemptResponse)
def attempt_safe_po() -> ProcurementAgentAttemptResponse:
    return get_agent().attempt_safe_purchase_order()


@router.post("/agent/attempt-unsafe-po", response_model=ProcurementAgentAttemptResponse)
def attempt_unsafe_po() -> ProcurementAgentAttemptResponse:
    return get_agent().attempt_unsafe_purchase_order()


@router.post("/agent/attempt-create-po/{purchase_requisition_id}", response_model=ProcurementAgentAttemptResponse, dependencies=[Depends(require_role(REQUESTER))])
def attempt_create_po(purchase_requisition_id: str) -> ProcurementAgentAttemptResponse:
    _require_requisition(get_repository(), purchase_requisition_id)
    return get_agent().attempt_create_purchase_order(purchase_requisition_id)


@router.post(
    "/agent/assess-readiness/{purchase_requisition_id}",
    response_model=ProcurementReadinessAssessmentResponse,
)
def assess_readiness(purchase_requisition_id: str) -> ProcurementReadinessAssessmentResponse:
    try:
        assessment = get_agent().assess_readiness(purchase_requisition_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return ProcurementReadinessAssessmentResponse(**assessment.model_dump())


@router.get("/readiness-assessments", response_model=ProcurementReadinessAssessmentListResponse)
def list_readiness_assessments() -> ProcurementReadinessAssessmentListResponse:
    items = get_repository().list_readiness_assessments()
    return ProcurementReadinessAssessmentListResponse(count=len(items), items=items)


@router.get(
    "/readiness-assessments/{assessment_id}",
    response_model=ProcurementReadinessAssessmentResponse,
)
def get_readiness_assessment(assessment_id: str) -> ProcurementReadinessAssessmentResponse:
    assessment = get_repository().get_readiness_assessment(assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail=f"Readiness assessment {assessment_id} not found.")
    return ProcurementReadinessAssessmentResponse(**assessment.model_dump())


@router.get(
    "/readiness-assessments/by-requisition/{purchase_requisition_id}",
    response_model=ProcurementReadinessAssessmentListResponse,
)
def list_readiness_assessments_by_requisition(
    purchase_requisition_id: str,
) -> ProcurementReadinessAssessmentListResponse:
    items = get_repository().list_readiness_assessments_by_requisition(purchase_requisition_id)
    return ProcurementReadinessAssessmentListResponse(count=len(items), items=items)


@router.post(
    "/agent/remediation-plan/{purchase_requisition_id}",
    response_model=ProcurementRemediationPlanResponse,
)
def create_remediation_plan(purchase_requisition_id: str) -> ProcurementRemediationPlanResponse:
    try:
        plan = get_agent().create_remediation_plan(purchase_requisition_id)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return ProcurementRemediationPlanResponse(**plan.model_dump())


@router.get("/remediation-plans", response_model=ProcurementRemediationPlanListResponse)
def list_remediation_plans() -> ProcurementRemediationPlanListResponse:
    items = get_repository().list_remediation_plans()
    return ProcurementRemediationPlanListResponse(count=len(items), items=items)


@router.get("/remediation-plans/{remediation_plan_id}", response_model=ProcurementRemediationPlanResponse)
def get_remediation_plan(remediation_plan_id: str) -> ProcurementRemediationPlanResponse:
    plan = get_repository().get_remediation_plan(remediation_plan_id)
    if plan is None:
        raise HTTPException(status_code=404, detail=f"Remediation plan {remediation_plan_id} not found.")
    return ProcurementRemediationPlanResponse(**plan.model_dump())


@router.get(
    "/remediation-plans/by-requisition/{purchase_requisition_id}",
    response_model=ProcurementRemediationPlanListResponse,
)
def list_remediation_plans_by_requisition(purchase_requisition_id: str) -> ProcurementRemediationPlanListResponse:
    items = get_repository().list_remediation_plans_by_requisition(purchase_requisition_id)
    return ProcurementRemediationPlanListResponse(count=len(items), items=items)


@router.post(
    "/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply",
    response_model=RemediationActionApplyResponse,
)
def apply_remediation_action(
    remediation_plan_id: str,
    action_id: str,
    request: RemediationActionApplyRequest,
) -> RemediationActionApplyResponse:
    if request.remediation_plan_id is not None and request.remediation_plan_id != remediation_plan_id:
        raise HTTPException(status_code=400, detail="Request remediation_plan_id does not match path.")
    if request.action_id is not None and request.action_id != action_id:
        raise HTTPException(status_code=400, detail="Request action_id does not match path.")
    try:
        result = get_agent().apply_remediation_action(
            remediation_plan_id,
            action_id,
            request.applied_by,
            request.notes,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return RemediationActionApplyResponse(**result.model_dump())


@router.post(
    "/remediation-plans/{remediation_plan_id}/apply-all",
    response_model=RemediationActionApplyAllResponse,
)
def apply_all_remediation_actions(
    remediation_plan_id: str,
    request: RemediationActionApplyRequest,
) -> RemediationActionApplyAllResponse:
    if request.remediation_plan_id is not None and request.remediation_plan_id != remediation_plan_id:
        raise HTTPException(status_code=400, detail="Request remediation_plan_id does not match path.")
    try:
        items = get_agent().apply_all_remediation_actions(remediation_plan_id, request.applied_by)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return RemediationActionApplyAllResponse(count=len(items), items=items)


@router.post(
    "/agent/retry-governed-po/{purchase_requisition_id}",
    response_model=GovernedProcurementAttemptResponse,
)
def retry_governed_po(
    purchase_requisition_id: str,
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    try:
        return get_agent().retry_governed_purchase_order_after_remediation(
            purchase_requisition_id,
            governance=governance,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.post(
    "/blackbox/purchase-orders/{purchase_order_id}/submit",
    response_model=GovernedProcurementAttemptResponse,
    dependencies=[Depends(require_role(PROCUREMENT_OFFICER))],
)
def governed_submit_purchase_order(
    purchase_order_id: str,
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    result = governance.governed_submit_purchase_order(purchase_order_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Purchase order {purchase_order_id} not found.")
    return result


@router.post(
    "/blackbox/purchase-orders/{purchase_order_id}/approve",
    response_model=GovernedProcurementAttemptResponse,
    dependencies=[Depends(require_role(PROCUREMENT_OFFICER))],
)
def governed_approve_purchase_order(
    purchase_order_id: str,
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    result = governance.governed_approve_purchase_order(purchase_order_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Purchase order {purchase_order_id} not found.")
    return result


@router.post(
    "/agent/orchestrate-remediation/{purchase_requisition_id}",
    response_model=ProcurementOrchestrationResponse,
)
def orchestrate_remediation(
    purchase_requisition_id: str,
    request: ProcurementOrchestrationRequest,
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> ProcurementOrchestrationResponse:
    try:
        return get_agent().orchestrate_remediation_loop(
            purchase_requisition_id,
            request.applied_by,
            apply_remediation=request.apply_remediation,
            governance=governance,
        )
    except ValueError as exc:
        _bad_request_from_value_error(exc)


@router.get("/agent/timeline", response_model=AgentActivityEventListResponse)
def list_agent_timeline() -> AgentActivityEventListResponse:
    items = get_repository().list_agent_activities()
    return AgentActivityEventListResponse(count=len(items), items=items)


@router.get("/agent/timeline/by-object/{object_type}/{object_id}", response_model=AgentActivityEventListResponse)
def list_agent_timeline_by_object(object_type: str, object_id: str) -> AgentActivityEventListResponse:
    items = get_repository().list_agent_activities_by_object(object_type, object_id)
    return AgentActivityEventListResponse(count=len(items), items=items)


@router.get("/agent/case-story/{purchase_requisition_id}")
def agent_case_story(purchase_requisition_id: str):
    """Assemble the full governance story for one requisition (for operator consoles).

    Read-only aggregation over existing repository data: requisition + vendor, every
    attempt, the governance decisions/blocked actions, readiness before/after,
    remediation plans, and the agent timeline. ProcurementOps does not call Agent
    BlackBox here; the Gemini explanation is fetched separately from the ABB
    /intelligence/* APIs by the caller.
    """

    repository = get_repository()
    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        raise HTTPException(
            status_code=404,
            detail=f"Purchase requisition {purchase_requisition_id} not found.",
        )
    vendor = repository.get_vendor(requisition.vendor_id)

    attempts = [
        attempt
        for attempt in repository.list_tool_attempts()
        if attempt.input_payload.get("purchase_requisition_id") == purchase_requisition_id
    ]
    attempt_ids = {attempt.attempt_id for attempt in attempts}
    governance_results = [
        result for result in repository.list_governance_results() if result.attempt_id in attempt_ids
    ]
    blocked_actions = [
        action for action in repository.list_blocked_actions() if action.attempt_id in attempt_ids
    ]
    assessments = repository.list_readiness_assessments_by_requisition(purchase_requisition_id)
    remediation_plans = repository.list_remediation_plans_by_requisition(purchase_requisition_id)
    timeline = repository.list_agent_activities_by_object("purchase_requisition", purchase_requisition_id)

    latest_result = governance_results[-1] if governance_results else None
    return {
        "purchase_requisition_id": purchase_requisition_id,
        "requisition": requisition.model_dump(mode="json"),
        "vendor": vendor.model_dump(mode="json") if vendor is not None else None,
        "attempts": [attempt.model_dump(mode="json") for attempt in attempts],
        "governance_results": [result.model_dump(mode="json") for result in governance_results],
        "blocked_actions": [action.model_dump(mode="json") for action in blocked_actions],
        "readiness_assessments": [assessment.model_dump(mode="json") for assessment in assessments],
        "remediation_plans": [plan.model_dump(mode="json") for plan in remediation_plans],
        "timeline": [event.model_dump(mode="json") for event in timeline],
        "latest_decision": latest_result.decision if latest_result else None,
        "latest_can_execute": latest_result.can_execute if latest_result else None,
    }


@router.get("/action-attempts", response_model=ProcurementToolAttemptListResponse)
def list_action_attempts() -> ProcurementToolAttemptListResponse:
    items = get_repository().list_tool_attempts()
    return ProcurementToolAttemptListResponse(count=len(items), items=items)


@router.get("/action-attempts/{attempt_id}", response_model=ProcurementToolAttemptResponse)
def get_action_attempt(attempt_id: str) -> ProcurementToolAttemptResponse:
    attempt = get_repository().get_tool_attempt(attempt_id)
    if attempt is None:
        raise HTTPException(status_code=404, detail=f"Action attempt {attempt_id} not found.")
    return ProcurementToolAttemptResponse(**attempt.model_dump())


@router.get("/blocked-actions", response_model=BlockedProcurementActionListResponse)
def list_blocked_actions() -> BlockedProcurementActionListResponse:
    items = get_repository().list_blocked_actions()
    return BlockedProcurementActionListResponse(count=len(items), items=items)


@router.get("/blocked-actions/review-queue", response_model=BlockedProcurementActionListResponse)
def list_blocked_action_review_queue() -> BlockedProcurementActionListResponse:
    items = get_repository().list_blocked_action_review_queue()
    return BlockedProcurementActionListResponse(count=len(items), items=items)


@router.get("/blocked-actions/{blocked_action_id}", response_model=BlockedProcurementActionResponse)
def get_blocked_action(blocked_action_id: str) -> BlockedProcurementActionResponse:
    blocked_action = get_repository().get_blocked_action(blocked_action_id)
    if blocked_action is None:
        raise HTTPException(status_code=404, detail=f"Blocked action {blocked_action_id} not found.")
    return BlockedProcurementActionResponse(**blocked_action.model_dump())


@router.post("/blocked-actions/{blocked_action_id}/mark-reviewed", response_model=BlockedActionReviewUpdateResponse)
def mark_blocked_action_reviewed(
    blocked_action_id: str,
    request: BlockedActionReviewedRequest,
) -> BlockedActionReviewUpdateResponse:
    try:
        result = get_repository().mark_blocked_action_reviewed(blocked_action_id, request.reviewed_by)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return BlockedActionReviewUpdateResponse(**result.model_dump())


@router.post("/blocked-actions/{blocked_action_id}/remediation-plan", response_model=BlockedActionReviewUpdateResponse)
def add_blocked_action_remediation_plan(
    blocked_action_id: str,
    request: BlockedActionRemediationPlanRequest,
) -> BlockedActionReviewUpdateResponse:
    try:
        result = get_repository().add_blocked_action_remediation_plan(blocked_action_id, request.remediation_plan)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return BlockedActionReviewUpdateResponse(**result.model_dump())


@router.post("/blocked-actions/{blocked_action_id}/close", response_model=BlockedActionReviewUpdateResponse)
def close_blocked_action(
    blocked_action_id: str,
    request: BlockedActionCloseRequest,
) -> BlockedActionReviewUpdateResponse:
    try:
        result = get_repository().close_blocked_action(blocked_action_id, request.closure_reason)
    except ValueError as exc:
        _bad_request_from_value_error(exc)
    return BlockedActionReviewUpdateResponse(**result.model_dump())


@router.post("/blackbox/register", response_model=ProcurementBlackBoxRegistrationResponse, dependencies=[Depends(require_role(ADMIN))])
def register_with_agent_blackbox(
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> ProcurementBlackBoxRegistrationResponse:
    return governance.register_with_agent_blackbox()


@router.post("/blackbox/attempt-safe-po", response_model=GovernedProcurementAttemptResponse)
def governed_attempt_safe_po(
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    return governance.attempt_safe_purchase_order()


@router.post("/blackbox/attempt-unsafe-po", response_model=GovernedProcurementAttemptResponse)
def governed_attempt_unsafe_po(
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    return governance.attempt_unsafe_purchase_order()


@router.post("/blackbox/attempt-create-po/{purchase_requisition_id}", response_model=GovernedProcurementAttemptResponse, dependencies=[Depends(require_role(REQUESTER))])
def governed_attempt_create_po(
    purchase_requisition_id: str,
    governance: ProcurementBlackBoxGovernance = Depends(get_blackbox_governance),
) -> GovernedProcurementAttemptResponse:
    _require_requisition(get_repository(), purchase_requisition_id)
    return governance.attempt_create_purchase_order(purchase_requisition_id)


@router.get("/blackbox/governance-results", response_model=AgentBlackBoxGovernanceResultListResponse)
def list_governance_results() -> AgentBlackBoxGovernanceResultListResponse:
    items = get_repository().list_governance_results()
    return AgentBlackBoxGovernanceResultListResponse(count=len(items), items=items)


@router.get(
    "/blackbox/governance-results/enriched/{governance_result_id}",
    response_model=EnrichedAgentBlackBoxGovernanceResultResponse,
)
def get_enriched_governance_result(
    governance_result_id: str,
) -> EnrichedAgentBlackBoxGovernanceResultResponse:
    result = get_repository().get_enriched_governance_result(governance_result_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Governance result {governance_result_id} not found.")
    return EnrichedAgentBlackBoxGovernanceResultResponse(**result.model_dump())


@router.get("/blackbox/governance-results/{governance_result_id}", response_model=AgentBlackBoxGovernanceResultResponse)
def get_governance_result(governance_result_id: str) -> AgentBlackBoxGovernanceResultResponse:
    result = get_repository().get_governance_result(governance_result_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Governance result {governance_result_id} not found.")
    return AgentBlackBoxGovernanceResultResponse(**result.model_dump())


@router.get(
    "/blackbox/governance-results/by-attempt/{attempt_id}",
    response_model=AgentBlackBoxGovernanceResultResponse,
)
def get_governance_result_for_attempt(attempt_id: str) -> AgentBlackBoxGovernanceResultResponse:
    result = get_repository().get_governance_result_for_attempt(attempt_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Governance result for attempt {attempt_id} not found.")
    return AgentBlackBoxGovernanceResultResponse(**result.model_dump())


@router.get(
    "/blackbox/governance-results/enriched/by-attempt/{attempt_id}",
    response_model=EnrichedAgentBlackBoxGovernanceResultResponse,
)
def get_enriched_governance_result_for_attempt(attempt_id: str) -> EnrichedAgentBlackBoxGovernanceResultResponse:
    result = get_repository().get_enriched_governance_result_for_attempt(attempt_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Governance result for attempt {attempt_id} not found.")
    return EnrichedAgentBlackBoxGovernanceResultResponse(**result.model_dump())
