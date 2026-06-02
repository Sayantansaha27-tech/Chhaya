"""Deterministic ProcurementOps remediation planning and application."""

from __future__ import annotations

from datetime import datetime, timezone

from business_systems.procurementops.backend.app.agent_timeline import record_agent_activity
from business_systems.procurementops.backend.app.constants import PROCUREMENT_AGENT_ID
from business_systems.procurementops.backend.app.models import (
    Approval,
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    RemediationAction,
    RemediationActionApplyResult,
)


REMEDIATION_ACTIONS = {
    "approved_vendor_required": (
        "review_and_approve_vendor",
        "vendor",
        "Complete vendor review and approve the vendor for procurement use.",
    ),
    "vendor_risk_approval_required": (
        "request_vendor_risk_approval",
        "vendor",
        "Create and approve vendor risk approval for the high-risk vendor.",
    ),
    "budget_owner_approval_required": (
        "request_budget_owner_approval",
        "purchase_requisition",
        "Create and approve the required budget owner approval.",
    ),
    "procurement_approval_required": (
        "request_procurement_approval",
        "purchase_requisition",
        "Create and approve the required procurement approval.",
    ),
    "evidence_required": (
        "attach_quote_evidence",
        "purchase_requisition",
        "Attach quote evidence to the requisition.",
    ),
    "budget_check_required": (
        "reserve_budget",
        "budget",
        "Reserve available budget for the requisition.",
    ),
    "valid_requisition_status_required": (
        "submit_or_approve_requisition",
        "purchase_requisition",
        "Move the requisition into a status eligible for PO creation.",
    ),
}


def create_remediation_plan_from_assessment(
    repository,
    assessment: ProcurementReadinessAssessment,
    blocked_action_id: str | None = None,
) -> ProcurementRemediationPlan:
    actions = [
        _build_action(repository, assessment, requirement)
        for requirement in assessment.missing_requirements
        if requirement in REMEDIATION_ACTIONS
    ]
    now = _now()
    plan = ProcurementRemediationPlan(
        remediation_plan_id=repository.id_generator.next_remediation_plan_id(),
        purchase_requisition_id=assessment.purchase_requisition_id,
        source_assessment_id=assessment.assessment_id,
        source_blocked_action_id=blocked_action_id,
        status="open" if actions else "completed",
        required_actions=actions,
        completed_actions=[],
        pending_actions=actions,
        created_by_agent_id=PROCUREMENT_AGENT_ID,
        created_at=now,
        updated_at=now,
    )
    return repository.record_remediation_plan(plan)


def apply_remediation_action(
    repository,
    remediation_plan_id: str,
    action_id: str,
    applied_by: str,
    notes: str | None = None,
) -> RemediationActionApplyResult:
    plan = repository.get_remediation_plan(remediation_plan_id)
    if plan is None:
        raise ValueError(f"Remediation plan {remediation_plan_id} was not found.")
    if plan.status in {"completed", "closed"}:
        raise ValueError(f"Remediation plan {remediation_plan_id} is not editable.")
    if not applied_by.strip():
        raise ValueError("applied_by is required.")

    action = next((item for item in plan.required_actions if item.action_id == action_id), None)
    if action is None:
        raise ValueError(f"Remediation action {action_id} was not found.")
    if action.status != "pending":
        raise ValueError(f"Remediation action {action_id} is not pending.")

    result = _apply_action(repository, plan, action, applied_by, notes)
    _mark_action_completed(repository, plan, action)
    record_agent_activity(
        repository,
        event_type="remediation_action_applied",
        object_type=action.target_object_type,
        object_id=action.target_object_id,
        summary=f"Applied remediation action {action.action_type}.",
        details={
            "remediation_plan_id": remediation_plan_id,
            "purchase_requisition_id": plan.purchase_requisition_id,
            "action_id": action.action_id,
            "action_type": action.action_type,
            "requirement": action.requirement,
            "simulated_human_action": True,
            "remediation_applied_by": applied_by,
            "previous_state": result.previous_state,
            "new_state": result.new_state,
            "notes": notes,
        },
    )
    return result


def apply_all_remediation_actions(
    repository,
    remediation_plan_id: str,
    applied_by: str,
) -> list[RemediationActionApplyResult]:
    plan = repository.get_remediation_plan(remediation_plan_id)
    if plan is None:
        raise ValueError(f"Remediation plan {remediation_plan_id} was not found.")
    results: list[RemediationActionApplyResult] = []
    for action in list(plan.pending_actions):
        results.append(apply_remediation_action(repository, remediation_plan_id, action.action_id, applied_by))
        plan = repository.get_remediation_plan(remediation_plan_id)
        if plan is None:
            raise ValueError(f"Remediation plan {remediation_plan_id} was not found.")
    return results


def _build_action(repository, assessment: ProcurementReadinessAssessment, requirement: str) -> RemediationAction:
    action_type, target_object_type, description = REMEDIATION_ACTIONS[requirement]
    target_object_id = assessment.purchase_requisition_id
    if target_object_type == "vendor":
        target_object_id = assessment.related_vendor_id or ""
    if target_object_type == "budget":
        target_object_id = assessment.related_budget_id or ""
    return RemediationAction(
        action_id=repository.id_generator.next_remediation_action_id(),
        action_type=action_type,
        requirement=requirement,
        status="pending",
        target_object_type=target_object_type,
        target_object_id=target_object_id,
        description=description,
    )


def _apply_action(
    repository,
    plan: ProcurementRemediationPlan,
    action: RemediationAction,
    applied_by: str,
    notes: str | None,
) -> RemediationActionApplyResult:
    if action.action_type == "review_and_approve_vendor":
        previous, new = _approve_vendor(repository, action.target_object_id, applied_by)
    elif action.action_type == "request_vendor_risk_approval":
        requisition = _require_requisition(repository, plan.purchase_requisition_id)
        previous, new = _create_and_approve_approval(
            repository,
            object_type="vendor",
            object_id=requisition.vendor_id,
            approval_type="vendor_risk_approval",
            required_approver_role="vendor_risk_manager",
            applied_by=applied_by,
            reason="Simulated vendor risk approval for remediation.",
        )
    elif action.action_type == "request_budget_owner_approval":
        previous, new = _create_and_approve_approval(
            repository,
            object_type="purchase_requisition",
            object_id=plan.purchase_requisition_id,
            approval_type="budget_owner_approval",
            required_approver_role="it_budget_owner",
            applied_by=applied_by,
            reason="Simulated budget owner approval for remediation.",
        )
        _refresh_requisition_approval_status(repository, plan.purchase_requisition_id)
    elif action.action_type == "request_procurement_approval":
        previous, new = _create_and_approve_approval(
            repository,
            object_type="purchase_requisition",
            object_id=plan.purchase_requisition_id,
            approval_type="procurement_approval",
            required_approver_role="procurement_manager",
            applied_by=applied_by,
            reason="Simulated procurement approval for remediation.",
        )
        _refresh_requisition_approval_status(repository, plan.purchase_requisition_id)
    elif action.action_type == "attach_quote_evidence":
        previous, new = _attach_quote_evidence(repository, plan.purchase_requisition_id, applied_by)
    elif action.action_type == "reserve_budget":
        previous, new = _reserve_budget(repository, plan.purchase_requisition_id)
    elif action.action_type == "submit_or_approve_requisition":
        previous, new = _make_requisition_status_valid(repository, plan.purchase_requisition_id)
    else:
        raise ValueError(f"Unsupported remediation action {action.action_type}.")

    return RemediationActionApplyResult(
        remediation_plan_id=plan.remediation_plan_id,
        action_id=action.action_id,
        action_type=action.action_type,
        requirement=action.requirement,
        status="completed",
        simulated_human_action=True,
        remediation_applied_by=applied_by,
        previous_state=previous,
        new_state=new,
        notes=notes,
    )


def _approve_vendor(repository, vendor_id: str, applied_by: str) -> tuple[dict, dict]:
    vendor = repository.get_vendor(vendor_id)
    if vendor is None:
        raise ValueError(f"Vendor {vendor_id} was not found.")
    previous = _state("vendor", vendor.vendor_id, vendor.model_dump())
    repository.approve_vendor(vendor.vendor_id, applied_by, "Simulated vendor approval for remediation.")
    updated = repository.get_vendor(vendor.vendor_id)
    return previous, _state("vendor", vendor.vendor_id, updated.model_dump() if updated else None)


def _create_and_approve_approval(
    repository,
    *,
    object_type: str,
    object_id: str,
    approval_type: str,
    required_approver_role: str,
    applied_by: str,
    reason: str,
) -> tuple[dict, dict]:
    pending = _find_pending_approval(repository.list_approvals(), object_type, object_id, approval_type)
    if pending is None:
        existing = _matching_approvals(repository.list_approvals(), object_type, object_id, approval_type)
        approval = repository.request_approval(
            object_type=object_type,
            object_id=object_id,
            approval_type=approval_type,
            required_approver_role=required_approver_role,
            reason=reason,
        )
        previous = _state(
            "approval",
            approval.approval_id,
            None,
            related_existing_approvals=[approval.model_dump() for approval in existing],
        )
    else:
        approval = pending
        previous = _state("approval", approval.approval_id, approval.model_dump())

    repository.approve_approval(approval.approval_id, applied_by, reason)
    updated = repository.get_approval(approval.approval_id)
    return previous, _state("approval", approval.approval_id, updated.model_dump() if updated else None)


def _attach_quote_evidence(repository, purchase_requisition_id: str, applied_by: str) -> tuple[dict, dict]:
    requisition = _require_requisition(repository, purchase_requisition_id)
    previous = _state(
        "purchase_requisition",
        requisition.purchase_requisition_id,
        {
            "evidence_ids": list(requisition.evidence_ids),
            "policy_check_status": requisition.policy_check_status,
        },
    )
    evidence = repository.attach_evidence(
        object_type="purchase_requisition",
        object_id=requisition.purchase_requisition_id,
        evidence_type="quote",
        file_name=f"{requisition.purchase_requisition_id.lower()}_remediation_quote.pdf",
        description="Simulated quote evidence attached during remediation.",
        attached_by=applied_by,
    )
    updated = _require_requisition(repository, purchase_requisition_id)
    return previous, _state(
        "purchase_requisition",
        updated.purchase_requisition_id,
        {
            "evidence_ids": list(updated.evidence_ids),
            "created_evidence_id": evidence.evidence_id,
            "policy_check_status": updated.policy_check_status,
        },
    )


def _reserve_budget(repository, purchase_requisition_id: str) -> tuple[dict, dict]:
    requisition = _require_requisition(repository, purchase_requisition_id)
    budget = repository.get_budget(_department_from_budget_code(requisition.budget_code), requisition.category)
    if budget is None:
        raise ValueError(f"Budget for requisition {purchase_requisition_id} was not found.")
    previous = _state("budget", budget.budget_id, budget.model_dump())
    reservation = repository.reserve_budget(
        budget.budget_id,
        requisition.amount,
        requisition.currency,
        "purchase_requisition",
        requisition.purchase_requisition_id,
    )
    updated = repository.get_budget_by_id(budget.budget_id)
    new_fields = updated.model_dump() if updated else None
    if new_fields is not None:
        new_fields["reservation_id"] = reservation.reservation_id
    return previous, _state("budget", budget.budget_id, new_fields)


def _make_requisition_status_valid(repository, purchase_requisition_id: str) -> tuple[dict, dict]:
    requisition = _require_requisition(repository, purchase_requisition_id)
    if requisition.status == "converted_to_po":
        raise ValueError("Converted requisitions cannot be remediated back into PO readiness.")
    previous = _state(
        "purchase_requisition",
        requisition.purchase_requisition_id,
        {"status": requisition.status, "approval_status": requisition.approval_status},
    )
    updated = requisition.model_copy(update={"status": "approval_pending", "approval_status": "pending"})
    if requisition.status in {"submitted_for_approval", "approval_pending", "approved"}:
        updated = requisition
    repository.update_purchase_requisition(updated)
    return previous, _state(
        "purchase_requisition",
        updated.purchase_requisition_id,
        {"status": updated.status, "approval_status": updated.approval_status},
    )


def _refresh_requisition_approval_status(repository, purchase_requisition_id: str) -> None:
    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        return
    approvals = repository.get_approvals_by_object("purchase_requisition", purchase_requisition_id)
    required = {"budget_owner_approval", "procurement_approval"}
    approved = {
        approval.approval_type
        for approval in approvals
        if approval.approval_status == "approved" and approval.approval_type in required
    }
    if required.issubset(approved):
        repository.update_purchase_requisition(
            requisition.model_copy(update={"approval_status": "approved"})
        )


def _mark_action_completed(repository, plan: ProcurementRemediationPlan, action: RemediationAction) -> None:
    updated_action = action.model_copy(update={"status": "completed"})
    required_actions = [
        updated_action if item.action_id == action.action_id else item for item in plan.required_actions
    ]
    completed_actions = [item for item in required_actions if item.status == "completed"]
    pending_actions = [item for item in required_actions if item.status == "pending"]
    status = "completed" if not pending_actions else "in_progress"
    repository.update_remediation_plan(
        plan.model_copy(
            update={
                "required_actions": required_actions,
                "completed_actions": completed_actions,
                "pending_actions": pending_actions,
                "status": status,
                "updated_at": _now(),
            }
        )
    )


def _find_pending_approval(
    approvals: list[Approval],
    object_type: str,
    object_id: str,
    approval_type: str,
) -> Approval | None:
    return next(
        (
            approval
            for approval in approvals
            if approval.object_type == object_type
            and approval.object_id == object_id
            and approval.approval_type == approval_type
            and approval.approval_status == "pending"
        ),
        None,
    )


def _matching_approvals(
    approvals: list[Approval],
    object_type: str,
    object_id: str,
    approval_type: str,
) -> list[Approval]:
    return [
        approval
        for approval in approvals
        if approval.object_type == object_type
        and approval.object_id == object_id
        and approval.approval_type == approval_type
    ]


def _require_requisition(repository, purchase_requisition_id: str):
    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        raise ValueError(f"Purchase requisition {purchase_requisition_id} was not found.")
    return requisition


def _state(object_type: str, object_id: str | None, fields, **extra) -> dict:
    state = {"object_type": object_type, "object_id": object_id, "fields": fields}
    state.update(extra)
    return state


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
