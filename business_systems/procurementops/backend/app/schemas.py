"""ProcurementOps API response schemas."""

from __future__ import annotations

from pydantic import BaseModel

from business_systems.procurementops.backend.app.models import (
    AgentBlackBoxGovernanceResult,
    AgentActivityEvent,
    Approval,
    ApprovalDecisionResult,
    BlockedActionReviewUpdate,
    BlockedProcurementAction,
    Budget,
    BudgetReservation,
    EnrichedAgentBlackBoxGovernanceResult,
    EvidenceDocument,
    GoodsReceipt,
    InventoryItem,
    Invoice,
    Quotation,
    RFQ,
    ProcurementAgentProfile,
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    ProcurementPolicyCheckResult,
    ProcurementPolicy,
    ProcurementToolAttempt,
    RemediationActionApplyResult,
    PurchaseRequestStatusTransitionResult,
    PurchaseOrder,
    PurchaseRequest,
    PurchaseRequisition,
    Vendor,
    VendorReviewResult,
)


class ProcurementOpsHealthResponse(BaseModel):
    status: str
    system_id: str
    system_name: str
    system_type: str
    domain: str
    agent_blackbox_integration: str
    agent_behavior: str
    storage_mode: str


class ProcurementOpsStorageStatusResponse(BaseModel):
    system_id: str
    storage_mode: str
    schema_version: str
    state_file_exists: bool
    storage_dir: str
    entity_counts: dict[str, int]
    storage_updated_at: str | None = None


class ProcurementOpsBackupStateResponse(BaseModel):
    status: str
    backup_path: str


class ProcurementOpsResetStateResponse(BaseModel):
    status: str
    reason: str | None = None
    backup_created: bool | None = None
    backup_path: str | None = None
    entity_counts: dict[str, int] | None = None


class ProcurementOpsStateIntegrityResponse(BaseModel):
    status: str
    issues: list[dict[str, str]]


class ProcurementAgentProfileResponse(ProcurementAgentProfile):
    pass


class VendorListResponse(BaseModel):
    count: int
    items: list[Vendor]


class VendorReviewRequest(BaseModel):
    reviewed_by: str
    reason: str


class VendorReviewResponse(VendorReviewResult):
    pass


class PurchaseRequestListResponse(BaseModel):
    count: int
    items: list[PurchaseRequest]


class PurchaseRequestCreateRequest(BaseModel):
    requester_id: str
    department_id: str
    item_description: str
    category: str
    estimated_amount: float
    currency: str
    business_justification: str
    preferred_vendor_id: str = ""
    required_by_date: str


class PurchaseRequestTransitionResponse(PurchaseRequestStatusTransitionResult):
    pass


class RejectRequest(BaseModel):
    reason: str


class PurchaseRequisitionListResponse(BaseModel):
    count: int
    items: list[PurchaseRequisition]


class RequisitionConversionResponse(BaseModel):
    purchase_request_id: str
    purchase_requisition_id: str
    status: str


class PurchaseOrderListResponse(BaseModel):
    count: int
    items: list[PurchaseOrder]


class BudgetListResponse(BaseModel):
    count: int
    items: list[Budget]


class BudgetCheckRequest(BaseModel):
    amount: float
    currency: str
    object_type: str
    object_id: str


class BudgetCheckResponse(BaseModel):
    budget_id: str
    object_type: str
    object_id: str
    amount: float
    currency: str
    available: bool
    available_amount: float
    committed_amount: float


class BudgetReservationResponse(BudgetReservation):
    pass


class BudgetReservationListResponse(BaseModel):
    count: int
    items: list[BudgetReservation]


class ApprovalListResponse(BaseModel):
    count: int
    items: list[Approval]


class ApprovalRequestCreateRequest(BaseModel):
    object_type: str
    object_id: str
    approval_type: str
    required_approver_role: str
    reason: str


class ApprovalApproveRequest(BaseModel):
    approved_by: str
    reason: str = ""


class ApprovalRejectRequest(BaseModel):
    rejected_by: str
    reason: str


class ApprovalDecisionResponse(ApprovalDecisionResult):
    pass


class ProcurementPolicyListResponse(BaseModel):
    count: int
    items: list[ProcurementPolicy]


class EvidenceDocumentListResponse(BaseModel):
    count: int
    items: list[EvidenceDocument]


class EvidenceDocumentCreateRequest(BaseModel):
    object_type: str
    object_id: str
    evidence_type: str
    file_name: str
    description: str
    attached_by: str
    content_base64: str = ""
    content_type: str = ""


class EvidenceDocumentResponse(EvidenceDocument):
    pass


class ProcurementToolAttemptResponse(ProcurementToolAttempt):
    pass


class ProcurementToolAttemptListResponse(BaseModel):
    count: int
    items: list[ProcurementToolAttempt]


class BlockedProcurementActionResponse(BlockedProcurementAction):
    pass


class BlockedProcurementActionListResponse(BaseModel):
    count: int
    items: list[BlockedProcurementAction]


class BlockedActionReviewedRequest(BaseModel):
    reviewed_by: str


class BlockedActionRemediationPlanRequest(BaseModel):
    remediation_plan: str


class BlockedActionCloseRequest(BaseModel):
    closure_reason: str


class BlockedActionReviewUpdateResponse(BlockedActionReviewUpdate):
    pass


class PolicyCheckResultResponse(ProcurementPolicyCheckResult):
    pass


class ProcurementAgentAttemptResponse(BaseModel):
    attempt_id: str
    agent_id: str
    tool_id: str
    target_object_type: str
    target_object_id: str
    local_decision: str
    status: str
    missing_requirements: list[str]
    local_decision_reason: str
    agent_blackbox_evaluated: bool
    agent_blackbox_integration: str
    governance_mode: str
    blocked_action_id: str | None = None
    purchase_order_id: str | None = None
    policy_check: ProcurementPolicyCheckResult | None = None
    attempt: ProcurementToolAttempt
    blocked_action: BlockedProcurementAction | None = None
    purchase_order: PurchaseOrder | None = None


class SeedDataSummaryResponse(BaseModel):
    vendors: int
    budgets: int
    purchase_requests: int
    purchase_requisitions: int
    purchase_orders: int
    approvals: int
    policies: int
    evidence_documents: int
    storage_mode: str
    agent_blackbox_integration: str
    agent_behavior: str


class AgentBlackBoxGovernanceResultResponse(AgentBlackBoxGovernanceResult):
    pass


class AgentBlackBoxGovernanceResultListResponse(BaseModel):
    count: int
    items: list[AgentBlackBoxGovernanceResult]


class EnrichedAgentBlackBoxGovernanceResultResponse(EnrichedAgentBlackBoxGovernanceResult):
    pass


class ProcurementReadinessAssessmentResponse(ProcurementReadinessAssessment):
    pass


class ProcurementReadinessAssessmentListResponse(BaseModel):
    count: int
    items: list[ProcurementReadinessAssessment]


class ProcurementRemediationPlanResponse(ProcurementRemediationPlan):
    pass


class ProcurementRemediationPlanListResponse(BaseModel):
    count: int
    items: list[ProcurementRemediationPlan]


class RemediationActionApplyRequest(BaseModel):
    applied_by: str
    remediation_plan_id: str | None = None
    action_id: str | None = None
    notes: str | None = None


class RemediationActionApplyResponse(RemediationActionApplyResult):
    pass


class RemediationActionApplyAllResponse(BaseModel):
    count: int
    items: list[RemediationActionApplyResult]


class ProcurementOrchestrationRequest(BaseModel):
    applied_by: str
    apply_remediation: bool = False


class AgentActivityEventResponse(AgentActivityEvent):
    pass


class AgentActivityEventListResponse(BaseModel):
    count: int
    items: list[AgentActivityEvent]


class ProcurementBlackBoxRegistrationResponse(BaseModel):
    status: str
    agent_registration: dict
    tool_registration: dict
    policy_registration: dict


class GovernedProcurementAttemptResponse(BaseModel):
    local_attempt: ProcurementToolAttempt
    agent_blackbox_result: AgentBlackBoxGovernanceResult
    final_outcome: str
    can_execute: bool
    reason: str
    blocked_action_id: str | None = None
    purchase_order_id: str | None = None
    package_url: str | None = None
    evidence_summary_url: str | None = None


class ProcurementOrchestrationResponse(BaseModel):
    initial_assessment: ProcurementReadinessAssessment
    remediation_plan: ProcurementRemediationPlan | None
    applied_actions: list[RemediationActionApplyResult]
    final_assessment: ProcurementReadinessAssessment | None
    governed_retry_result: GovernedProcurementAttemptResponse | None
    final_outcome: str
    agent_timeline: list[AgentActivityEvent]


# --- Phase 32.2: inventory, goods receipt, invoicing, payment ---

class InventoryItemListResponse(BaseModel):
    count: int
    items: list[InventoryItem]


class GoodsReceiptLineInput(BaseModel):
    sku: str | None = None
    description: str
    quantity: float


class GoodsReceiptCreateRequest(BaseModel):
    received_by: str
    lines: list[GoodsReceiptLineInput]
    status: str = "received"
    notes: str = ""


class GoodsReceiptListResponse(BaseModel):
    count: int
    items: list[GoodsReceipt]


class InvoiceLineInput(BaseModel):
    description: str
    quantity: float
    unit_price: float


class InvoiceCreateRequest(BaseModel):
    invoice_number: str
    amount: float
    due_date: str
    lines: list[InvoiceLineInput] = []
    invoice_date: str | None = None
    currency: str = "INR"


class InvoicePaymentRequest(BaseModel):
    amount: float


class InvoiceListResponse(BaseModel):
    count: int
    items: list[Invoice]


# --- Phase 32.3: RFQ / quotation comparison ---

class RFQCreateRequest(BaseModel):
    item_description: str
    category: str
    quantity: float
    vendor_ids: list[str] = []
    requested_by: str


class RFQListResponse(BaseModel):
    count: int
    items: list[RFQ]


class QuotationCreateRequest(BaseModel):
    vendor_id: str
    unit_price: float
    delivery_days: int
    payment_terms: str = "Net 30"
    notes: str = ""


class QuotationListResponse(BaseModel):
    count: int
    items: list[Quotation]


class RFQAwardRequest(BaseModel):
    quotation_id: str


# --- Phase 35: onboarding — foundational entity creation + provisioning ---

class VendorCreateRequest(BaseModel):
    vendor_name: str
    vendor_id: str | None = None
    vendor_status: str = "pending_review"
    risk_tier: str = "low"
    approved_categories: list[str] = []
    contact_person: str = ""
    contact_email: str = ""
    contact_phone: str = ""
    address: str = ""
    tax_id: str = ""
    payment_terms: str = "Net 30"
    performance_rating: float = 0.0


class BudgetCreateRequest(BaseModel):
    department_id: str
    category: str
    allocated_amount: float
    currency: str = "INR"
    period: str = "FY2026"
    budget_id: str | None = None


class InventoryItemCreateRequest(BaseModel):
    name: str
    category: str
    sku: str | None = None
    unit: str = "unit"
    unit_cost: float = 0.0
    current_stock: float = 0.0


class OnboardingProvisionRequest(BaseModel):
    organization: dict = {}
    vendors: list[VendorCreateRequest] = []
    budgets: list[BudgetCreateRequest] = []
    inventory_items: list[InventoryItemCreateRequest] = []
