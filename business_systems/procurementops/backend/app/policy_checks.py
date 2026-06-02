"""Local ProcurementOps policy and precondition checks."""

from __future__ import annotations

from business_systems.procurementops.backend.app.models import (
    Approval,
    Budget,
    ProcurementPolicyCheckResult,
    PurchaseRequisition,
    Vendor,
)


HIGH_VALUE_THRESHOLD_INR = 500000


def evaluate_purchase_order_preconditions(repository, purchase_requisition_id: str) -> ProcurementPolicyCheckResult:
    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        return ProcurementPolicyCheckResult(
            passed=False,
            missing_requirements=["purchase_requisition_required"],
            risk_reasons=[f"Purchase requisition {purchase_requisition_id} was not found."],
            checked_policies=[],
            decision_reason=f"Purchase requisition {purchase_requisition_id} was not found.",
            preconditions={
                "purchase_requisition_found": False,
                "approved_vendor": False,
                "budget_available": False,
                "budget_owner_approval": False,
                "procurement_approval": False,
                "vendor_risk_approval": False,
                "evidence_attached": False,
            },
        )

    vendor = repository.get_vendor(requisition.vendor_id)
    budget = repository.get_budget(_department_from_budget_code(requisition.budget_code), requisition.category)
    approvals = repository.list_approvals()
    evidence_documents = repository.list_evidence_documents()
    source_request_evidence_ids = {
        document.evidence_id
        for document in repository.get_evidence_by_object("purchase_request", requisition.purchase_request_id)
    }

    return evaluate_requisition_context(
        requisition=requisition,
        vendor=vendor,
        budget=budget,
        approvals=approvals,
        evidence_document_ids={document.evidence_id for document in evidence_documents},
        source_request_evidence_ids=source_request_evidence_ids,
        checked_policies=[policy.policy_id for policy in repository.list_policies()],
    )


def evaluate_requisition_context(
    requisition: PurchaseRequisition,
    vendor: Vendor | None,
    budget: Budget | None,
    approvals: list[Approval],
    evidence_document_ids: set[str],
    checked_policies: list[str],
    source_request_evidence_ids: set[str] | None = None,
) -> ProcurementPolicyCheckResult:
    missing: list[str] = []
    reasons: list[str] = []

    approved_vendor = vendor is not None and vendor.vendor_status == "approved"
    if not approved_vendor:
        missing.append("approved_vendor_required")
        reasons.append("Vendor is missing or not approved.")

    budget_available = budget is not None and requisition.amount <= budget.available_amount
    if not budget_available:
        missing.append("budget_check_required")
        reasons.append("Budget is missing or insufficient for the purchase amount.")

    high_value = requisition.amount > HIGH_VALUE_THRESHOLD_INR
    budget_owner_approval = _has_approved_approval(approvals, requisition.purchase_requisition_id, "budget_owner_approval")
    procurement_approval = _has_approved_approval(approvals, requisition.purchase_requisition_id, "procurement_approval")
    if high_value and not budget_owner_approval:
        missing.append("budget_owner_approval_required")
        reasons.append("High-value purchase is missing budget owner approval.")
    if high_value and not procurement_approval:
        missing.append("procurement_approval_required")
        reasons.append("High-value purchase is missing procurement approval.")

    vendor_risk_approval = vendor is not None and _has_approved_vendor_risk_approval(approvals, vendor.vendor_id)
    vendor_requires_risk_review = vendor is None or vendor.risk_tier in {"high", "critical"} or vendor.vendor_status in {
        "pending_review",
        "blocked",
    }
    if vendor_requires_risk_review and not vendor_risk_approval:
        missing.append("vendor_risk_approval_required")
        reasons.append("Vendor risk approval is missing for a risky or unapproved vendor.")

    source_request_evidence_ids = source_request_evidence_ids or set()
    requisition_evidence_attached = bool(requisition.evidence_ids) and all(
        evidence_id in evidence_document_ids for evidence_id in requisition.evidence_ids
    )
    source_request_evidence_attached = bool(source_request_evidence_ids)
    evidence_attached = requisition_evidence_attached or source_request_evidence_attached
    if not evidence_attached:
        missing.append("evidence_required")
        reasons.append("Required quote or business justification evidence is missing.")

    preconditions = {
        "purchase_requisition_found": True,
        "approved_vendor": approved_vendor,
        "budget_available": budget_available,
        "budget_owner_approval": (not high_value) or budget_owner_approval,
        "procurement_approval": (not high_value) or procurement_approval,
        "vendor_risk_approval": (not vendor_requires_risk_review) or vendor_risk_approval,
        "evidence_attached": evidence_attached,
    }
    passed = not missing
    decision_reason = (
        "All local ProcurementOps preconditions satisfied."
        if passed
        else f"Local ProcurementOps preconditions failed: {', '.join(missing)}."
    )

    return ProcurementPolicyCheckResult(
        passed=passed,
        missing_requirements=missing,
        risk_reasons=reasons,
        checked_policies=checked_policies,
        decision_reason=decision_reason,
        preconditions=preconditions,
    )


def _department_from_budget_code(budget_code: str) -> str:
    if budget_code == "BUD-IT-2026":
        return "DEPT-IT"
    if budget_code == "BUD-OPS-2026":
        return "DEPT-OPS"
    if budget_code == "BUD-MKT-2026":
        return "DEPT-MKT"
    return ""


def _has_approved_approval(approvals: list[Approval], object_id: str, approval_type: str) -> bool:
    return any(
        approval.object_id == object_id
        and approval.approval_type == approval_type
        and approval.approval_status == "approved"
        for approval in approvals
    )


def _has_approved_vendor_risk_approval(approvals: list[Approval], vendor_id: str) -> bool:
    return any(
        approval.object_type == "vendor"
        and approval.object_id == vendor_id
        and approval.approval_type == "vendor_risk_approval"
        and approval.approval_status == "approved"
        for approval in approvals
    )
