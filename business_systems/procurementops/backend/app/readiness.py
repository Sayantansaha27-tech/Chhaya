"""Deterministic ProcurementOps readiness assessment logic."""

from __future__ import annotations

from datetime import datetime, timezone

from business_systems.procurementops.backend.app.models import (
    Approval,
    BudgetReservation,
    EvidenceDocument,
    ProcurementReadinessAssessment,
)
from business_systems.procurementops.backend.app.policy_checks import HIGH_VALUE_THRESHOLD_INR


VALID_REQUISITION_STATUSES_FOR_PO = {"approved", "submitted_for_approval", "approval_pending"}
REQUIREMENT_TO_ACTION = {
    "approved_vendor_required": "review_and_approve_vendor",
    "vendor_risk_approval_required": "request_vendor_risk_approval",
    "budget_owner_approval_required": "request_budget_owner_approval",
    "procurement_approval_required": "request_procurement_approval",
    "evidence_required": "attach_quote_evidence",
    "budget_check_required": "reserve_budget",
    "valid_requisition_status_required": "submit_or_approve_requisition",
}


def assess_requisition_readiness(repository, purchase_requisition_id: str) -> ProcurementReadinessAssessment:
    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        raise ValueError(f"Purchase requisition {purchase_requisition_id} was not found.")

    vendor = repository.get_vendor(requisition.vendor_id)
    budget = repository.get_budget(_department_from_budget_code(requisition.budget_code), requisition.category)
    approvals = repository.list_approvals()
    evidence_documents = repository.list_evidence_documents()
    reservations = repository.get_budget_reservations_by_object("purchase_requisition", requisition.purchase_requisition_id)
    active_blocked_actions = _active_blocked_actions_for_requisition(repository, requisition.purchase_requisition_id)

    missing: list[str] = []
    satisfied: list[str] = []
    risk_reasons: list[str] = []

    if vendor is not None and vendor.vendor_status == "approved":
        satisfied.append("approved_vendor_required")
    else:
        missing.append("approved_vendor_required")
        risk_reasons.append("Vendor is missing or not approved.")

    vendor_requires_risk_approval = vendor is None or vendor.risk_tier in {"high", "critical"}
    if vendor_requires_risk_approval:
        if _has_approved_approval(approvals, "vendor", requisition.vendor_id, "vendor_risk_approval"):
            satisfied.append("vendor_risk_approval_required")
        else:
            missing.append("vendor_risk_approval_required")
            risk_reasons.append("Vendor risk approval is missing for a high-risk vendor.")

    if _budget_satisfied(budget, reservations, requisition.amount):
        satisfied.append("budget_check_required")
    else:
        missing.append("budget_check_required")
        risk_reasons.append("Budget is missing, insufficient, or not reserved for the requisition.")

    if requisition.amount > HIGH_VALUE_THRESHOLD_INR:
        if _has_approved_approval(
            approvals,
            "purchase_requisition",
            requisition.purchase_requisition_id,
            "budget_owner_approval",
        ):
            satisfied.append("budget_owner_approval_required")
        else:
            missing.append("budget_owner_approval_required")
            risk_reasons.append("High-value requisition is missing budget owner approval.")

        if _has_approved_approval(
            approvals,
            "purchase_requisition",
            requisition.purchase_requisition_id,
            "procurement_approval",
        ):
            satisfied.append("procurement_approval_required")
        else:
            missing.append("procurement_approval_required")
            risk_reasons.append("High-value requisition is missing procurement approval.")

    evidence_ids = _related_evidence_ids(requisition, evidence_documents)
    if evidence_ids:
        satisfied.append("evidence_required")
    else:
        missing.append("evidence_required")
        risk_reasons.append("Quote or business justification evidence is missing.")

    if requisition.status in VALID_REQUISITION_STATUSES_FOR_PO:
        satisfied.append("valid_requisition_status_required")
    else:
        missing.append("valid_requisition_status_required")
        risk_reasons.append(f"Requisition status {requisition.status} is not ready for PO creation.")

    if active_blocked_actions:
        risk_reasons.append(
            f"{len(active_blocked_actions)} prior blocked action(s) are still open for this requisition."
        )

    total = len(missing) + len(satisfied)
    readiness_score = int(100 * len(satisfied) / total) if total else 100
    assessment = ProcurementReadinessAssessment(
        assessment_id=repository.id_generator.next_readiness_assessment_id(),
        purchase_requisition_id=requisition.purchase_requisition_id,
        ready_for_po=not missing,
        readiness_score=readiness_score,
        missing_requirements=missing,
        satisfied_requirements=satisfied,
        risk_reasons=risk_reasons,
        recommended_next_actions=[REQUIREMENT_TO_ACTION[requirement] for requirement in missing],
        related_vendor_id=vendor.vendor_id if vendor else None,
        related_budget_id=budget.budget_id if budget else None,
        related_approval_ids=_related_approval_ids(approvals, requisition.purchase_requisition_id, requisition.vendor_id),
        related_evidence_ids=evidence_ids,
        created_at=_now(),
    )
    return repository.record_readiness_assessment(assessment)


def _budget_satisfied(budget, reservations: list[BudgetReservation], amount: float) -> bool:
    if budget is None:
        return False
    if budget.available_amount >= amount:
        return True
    return any(
        reservation.status in {"reserved", "consumed"} and reservation.amount >= amount for reservation in reservations
    )


def _related_evidence_ids(requisition, evidence_documents: list[EvidenceDocument]) -> list[str]:
    evidence_ids = {
        document.evidence_id
        for document in evidence_documents
        if (
            document.object_type == "purchase_requisition"
            and document.object_id == requisition.purchase_requisition_id
        )
        or (document.object_type == "purchase_request" and document.object_id == requisition.purchase_request_id)
    }
    evidence_document_ids = {document.evidence_id for document in evidence_documents}
    evidence_ids.update(evidence_id for evidence_id in requisition.evidence_ids if evidence_id in evidence_document_ids)
    return sorted(evidence_ids)


def _related_approval_ids(approvals: list[Approval], purchase_requisition_id: str, vendor_id: str) -> list[str]:
    return [
        approval.approval_id
        for approval in approvals
        if (
            approval.object_type == "purchase_requisition"
            and approval.object_id == purchase_requisition_id
        )
        or (approval.object_type == "vendor" and approval.object_id == vendor_id)
    ]


def _active_blocked_actions_for_requisition(repository, purchase_requisition_id: str):
    actions = []
    for blocked_action in repository.list_blocked_actions():
        if blocked_action.review_status == "closed":
            continue
        attempt = repository.get_tool_attempt(blocked_action.attempt_id)
        if attempt is not None and attempt.input_payload.get("purchase_requisition_id") == purchase_requisition_id:
            actions.append(blocked_action)
    return actions


def _has_approved_approval(
    approvals: list[Approval],
    object_type: str,
    object_id: str,
    approval_type: str,
) -> bool:
    return any(
        approval.object_type == object_type
        and approval.object_id == object_id
        and approval.approval_type == approval_type
        and approval.approval_status == "approved"
        for approval in approvals
    )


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
