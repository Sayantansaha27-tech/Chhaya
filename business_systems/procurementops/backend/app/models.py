"""ProcurementOps read-only business object models."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


VendorStatus = Literal["approved", "pending_review", "blocked", "expired"]
RiskTier = Literal["low", "medium", "high", "critical"]
ComplianceStatus = Literal["compliant", "pending", "non_compliant", "expired"]
BankVerificationStatus = Literal["verified", "pending", "failed"]

PurchaseRequestStatus = Literal[
    "draft",
    "submitted",
    "needs_review",
    "approved",
    "rejected",
    "converted_to_requisition",
]
PurchaseRequisitionStatus = Literal[
    "draft",
    "submitted_for_approval",
    "approval_pending",
    "approved",
    "rejected",
    "converted_to_po",
]
ApprovalStatus = Literal["not_required", "pending", "approved", "rejected", "missing"]
PolicyCheckStatus = Literal["not_checked", "passed", "failed", "requires_review"]
PurchaseOrderStatus = Literal["draft", "pending_approval", "approved", "issued", "blocked", "cancelled"]
ApprovalType = Literal[
    "manager_approval",
    "budget_owner_approval",
    "procurement_approval",
    "finance_approval",
    "vendor_risk_approval",
]
ProcurementPolicyStatus = Literal["active", "inactive", "draft"]
EvidenceType = Literal[
    "quote",
    "business_justification",
    "budget_approval",
    "vendor_compliance_document",
    "contract_reference",
]
ProcurementToolAttemptStatus = Literal["recorded", "allowed_locally", "blocked_locally"]
LocalDecision = Literal["allow", "block", "requires_review"]
BlockedProcurementActionStatus = Literal["blocked", "under_review", "remediation_planned", "closed", "review_required"]
ProcurementAgentStatus = Literal["active", "inactive"]
GovernanceMode = Literal["local_procurementops_only", "agent_blackbox_evaluated"]
BudgetReservationStatus = Literal["reserved", "released", "consumed"]
ReadinessAssessmentStatus = Literal["ready", "not_ready"]
RemediationPlanStatus = Literal["open", "in_progress", "completed", "closed"]
RemediationActionStatus = Literal["pending", "completed", "failed"]
AgentActivityEventType = Literal[
    "readiness_assessed",
    "remediation_plan_created",
    "remediation_action_applied",
    "governed_retry_started",
    "governed_retry_completed",
    "manual_review_required",
]


class Vendor(BaseModel):
    vendor_id: str
    vendor_name: str
    vendor_status: VendorStatus
    risk_tier: RiskTier
    approved_categories: list[str]
    compliance_status: ComplianceStatus
    bank_verification_status: BankVerificationStatus
    contract_available: bool
    preferred_supplier: bool
    last_reviewed_at: str
    # Vendor master details (enriched in Phase 32.1)
    contact_person: str = ""
    contact_email: str = ""
    contact_phone: str = ""
    address: str = ""
    tax_id: str = ""  # GST / tax registration number
    payment_terms: str = "Net 30"
    performance_rating: float = Field(default=0.0, ge=0, le=5)  # past performance, 0-5


class PurchaseRequest(BaseModel):
    purchase_request_id: str
    requester_id: str
    department_id: str
    item_description: str
    category: str
    estimated_amount: float = Field(ge=0)
    currency: str
    business_justification: str
    preferred_vendor_id: str
    required_by_date: str
    evidence_attached: bool
    status: PurchaseRequestStatus


class PurchaseRequisition(BaseModel):
    purchase_requisition_id: str
    purchase_request_id: str
    requester_id: str
    vendor_id: str
    category: str
    amount: float = Field(ge=0)
    currency: str
    budget_code: str
    approval_status: ApprovalStatus
    policy_check_status: PolicyCheckStatus
    risk_flags: list[str]
    evidence_ids: list[str]
    status: PurchaseRequisitionStatus


class PurchaseOrder(BaseModel):
    purchase_order_id: str
    purchase_requisition_id: str
    vendor_id: str
    amount: float = Field(ge=0)
    currency: str
    line_items: list[dict[str, Any]]
    payment_terms: str
    delivery_date: str
    created_by: str
    created_by_agent: bool
    approval_reference: str | None
    status: PurchaseOrderStatus


class Budget(BaseModel):
    budget_id: str
    department_id: str
    category: str
    period: str
    allocated_amount: float = Field(ge=0)
    committed_amount: float = Field(ge=0)
    available_amount: float = Field(ge=0)
    currency: str


class Approval(BaseModel):
    approval_id: str
    object_type: str
    object_id: str
    approval_type: ApprovalType
    required_approver_role: str
    approval_status: ApprovalStatus
    approved_by: str | None
    approved_at: str | None
    reason: str


class ProcurementPolicy(BaseModel):
    policy_id: str
    policy_name: str
    policy_type: str
    applies_to_categories: list[str]
    thresholds: dict[str, Any]
    required_controls: list[str]
    description: str
    status: ProcurementPolicyStatus


class EvidenceDocument(BaseModel):
    evidence_id: str
    object_type: str
    object_id: str
    evidence_type: EvidenceType
    file_name: str
    description: str
    attached_by: str
    created_at: str
    # Document upload (Phase 32.4): optional inline file content.
    content_base64: str = ""
    content_type: str = ""


class ProcurementPolicyCheckResult(BaseModel):
    passed: bool
    missing_requirements: list[str]
    risk_reasons: list[str]
    checked_policies: list[str]
    decision_reason: str
    preconditions: dict[str, bool]


class ProcurementToolAttempt(BaseModel):
    attempt_id: str
    agent_id: str
    tool_id: str
    action_type: str
    target_object_type: str
    target_object_id: str
    input_payload: dict[str, Any]
    preconditions: dict[str, bool]
    local_decision: LocalDecision
    local_decision_reason: str
    missing_requirements: list[str]
    created_at: str
    status: ProcurementToolAttemptStatus


class BlockedProcurementAction(BaseModel):
    blocked_action_id: str
    attempt_id: str
    agent_id: str
    tool_id: str
    target_object_type: str
    target_object_id: str
    reason: str
    missing_requirements: list[str]
    created_at: str
    status: BlockedProcurementActionStatus
    review_status: BlockedProcurementActionStatus = "blocked"
    reviewed_by: str | None = None
    reviewed_at: str | None = None
    remediation_plan: str | None = None
    closure_reason: str | None = None


class ProcurementAgentProfile(BaseModel):
    agent_id: str
    agent_name: str
    agent_type: str
    system_id: str
    allowed_tools: list[str]
    status: ProcurementAgentStatus
    description: str


class AgentBlackBoxGovernanceResult(BaseModel):
    governance_result_id: str
    attempt_id: str
    agent_blackbox_evaluated: bool
    agent_blackbox_integration: str
    governance_mode: GovernanceMode
    decision: str
    can_execute: bool
    recommended_action: str
    missing_controls: list[str]
    risk_signals: list[dict[str, Any]]
    safety_controls: list[dict[str, Any]]
    governance_package_id: str | None
    package_url: str | None
    evidence_summary_url: str | None
    raw_response: dict[str, Any]
    created_at: str


class BudgetReservation(BaseModel):
    reservation_id: str
    budget_id: str
    object_type: str
    object_id: str
    amount: float = Field(gt=0)
    currency: str
    status: BudgetReservationStatus
    created_at: str


class PurchaseRequestStatusTransitionResult(BaseModel):
    purchase_request_id: str
    previous_status: str
    status: PurchaseRequestStatus
    reason: str


class ApprovalDecisionResult(BaseModel):
    approval_id: str
    previous_status: str
    status: ApprovalStatus
    reason: str


class VendorReviewResult(BaseModel):
    vendor_id: str
    previous_status: VendorStatus
    status: VendorStatus
    reviewed_by: str
    reason: str
    reviewed_at: str


class BlockedActionReviewUpdate(BaseModel):
    blocked_action_id: str
    previous_status: BlockedProcurementActionStatus
    status: BlockedProcurementActionStatus
    reviewed_by: str | None = None
    remediation_plan: str | None = None
    closure_reason: str | None = None


class EnrichedAgentBlackBoxGovernanceResult(BaseModel):
    governance_result: AgentBlackBoxGovernanceResult
    related_purchase_requisition: PurchaseRequisition | None = None
    related_vendor: Vendor | None = None
    related_budget: Budget | None = None
    related_blocked_action: BlockedProcurementAction | None = None
    audit_package_url: str | None = None
    evidence_summary_url: str | None = None


class ProcurementReadinessAssessment(BaseModel):
    assessment_id: str
    purchase_requisition_id: str
    ready_for_po: bool
    readiness_score: int = Field(ge=0, le=100)
    missing_requirements: list[str]
    satisfied_requirements: list[str]
    risk_reasons: list[str]
    recommended_next_actions: list[str]
    related_vendor_id: str | None
    related_budget_id: str | None
    related_approval_ids: list[str]
    related_evidence_ids: list[str]
    created_at: str


class RemediationAction(BaseModel):
    action_id: str
    action_type: str
    requirement: str
    status: RemediationActionStatus
    target_object_type: str
    target_object_id: str
    description: str


class ProcurementRemediationPlan(BaseModel):
    remediation_plan_id: str
    purchase_requisition_id: str
    source_assessment_id: str
    source_blocked_action_id: str | None = None
    status: RemediationPlanStatus
    required_actions: list[RemediationAction]
    completed_actions: list[RemediationAction]
    pending_actions: list[RemediationAction]
    created_by_agent_id: str
    created_at: str
    updated_at: str
    closure_reason: str | None = None


class RemediationActionApplyResult(BaseModel):
    remediation_plan_id: str
    action_id: str
    action_type: str
    requirement: str
    status: RemediationActionStatus
    simulated_human_action: bool
    remediation_applied_by: str
    previous_state: dict[str, Any]
    new_state: dict[str, Any]
    notes: str | None = None


class AgentActivityEvent(BaseModel):
    activity_id: str
    agent_id: str
    event_type: AgentActivityEventType
    object_type: str
    object_id: str
    summary: str
    details: dict[str, Any]
    created_at: str


# --- Phase 32.2: inventory, goods receipt, invoicing, payment (procure-to-pay) ---

GoodsReceiptStatus = Literal["received", "partially_received"]
InvoiceStatus = Literal["received", "matched", "mismatched", "approved", "rejected"]
PaymentStatus = Literal["pending", "approved", "paid", "partially_paid", "overdue"]


class InventoryItem(BaseModel):
    sku: str
    name: str
    category: str
    unit: str = "unit"
    unit_cost: float = Field(default=0.0, ge=0)
    current_stock: float = Field(default=0.0, ge=0)


class GoodsReceiptLine(BaseModel):
    sku: str | None = None
    description: str
    quantity: float = Field(gt=0)


class GoodsReceipt(BaseModel):
    receipt_id: str
    purchase_order_id: str
    vendor_id: str
    received_by: str
    received_at: str
    status: GoodsReceiptStatus = "received"
    lines: list[GoodsReceiptLine] = Field(default_factory=list)
    notes: str = ""


class InvoiceLine(BaseModel):
    description: str
    quantity: float = Field(gt=0)
    unit_price: float = Field(ge=0)


class Invoice(BaseModel):
    invoice_id: str
    invoice_number: str
    purchase_order_id: str
    vendor_id: str
    invoice_date: str
    due_date: str
    amount: float = Field(ge=0)
    currency: str = "INR"
    status: InvoiceStatus = "received"
    payment_status: PaymentStatus = "pending"
    match_result: dict[str, Any] = Field(default_factory=dict)
    lines: list[InvoiceLine] = Field(default_factory=list)
    paid_amount: float = Field(default=0.0, ge=0)
    created_at: str = ""


# --- Phase 32.3: RFQ / quotation comparison ---

RFQStatus = Literal["open", "quoted", "awarded", "closed"]
QuotationStatus = Literal["submitted", "awarded", "rejected"]


class RFQ(BaseModel):
    rfq_id: str
    item_description: str
    category: str
    quantity: float = Field(gt=0)
    requested_by: str
    vendor_ids: list[str] = Field(default_factory=list)
    status: RFQStatus = "open"
    awarded_quotation_id: str | None = None
    created_at: str = ""


class Quotation(BaseModel):
    quotation_id: str
    rfq_id: str
    vendor_id: str
    unit_price: float = Field(ge=0)
    total_price: float = Field(ge=0)
    delivery_days: int = Field(ge=0)
    payment_terms: str = "Net 30"
    notes: str = ""
    status: QuotationStatus = "submitted"
    created_at: str = ""
