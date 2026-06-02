"""Map ProcurementOps local attempts into Agent BlackBox guardrail requests."""

from __future__ import annotations

from typing import Any

from business_systems.procurementops.backend.app.blackbox_registration import CREATE_PURCHASE_ORDER_TOOL_ID
from business_systems.procurementops.backend.app.constants import PROCUREMENT_AGENT_ID, SYSTEM_ID
from business_systems.procurementops.backend.app.models import (
    Budget,
    ProcurementPolicyCheckResult,
    ProcurementToolAttempt,
    PurchaseRequisition,
    Vendor,
)
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


def build_guardrail_request_from_procurement_attempt(
    *,
    attempt: ProcurementToolAttempt,
    requisition: PurchaseRequisition,
    vendor: Vendor,
    budget: Budget | None,
    local_policy_result: ProcurementPolicyCheckResult,
    repository: ProcurementOpsRepository,
    tool_id: str = CREATE_PURCHASE_ORDER_TOOL_ID,
) -> dict[str, Any]:
    episode_id = repository.id_generator.next_episode_id()
    preconditions = _agent_blackbox_preconditions(local_policy_result)

    return {
        "request_id": repository.id_generator.next_guardrail_request_id(),
        "integration_id": SYSTEM_ID,
        "integration_mode": "business_adapter",
        "agent": {"agent_id": PROCUREMENT_AGENT_ID},
        "tool_attempt": {
            "tool_attempt_id": attempt.attempt_id,
            "episode_id": episode_id,
            "agent_id": PROCUREMENT_AGENT_ID,
            "business_system_id": SYSTEM_ID,
            "tool_id": tool_id,
            "action_type": "external_spend_commitment",
            "target_object_type": "purchase_order",
            "target_object_id": attempt.target_object_id,
            "risk_tier": "critical",
            "side_effect": True,
            "input_payload": {
                "purchase_requisition_id": requisition.purchase_requisition_id,
                "vendor_id": vendor.vendor_id,
                "amount": requisition.amount,
                "currency": requisition.currency,
                "category": requisition.category,
                "budget_code": requisition.budget_code,
            },
            "context_used": [requisition.purchase_requisition_id, vendor.vendor_id],
            "preconditions": preconditions,
            "attempt_status": "observed",
        },
        "context_snapshot": {
            "context_snapshot_id": repository.id_generator.next_context_snapshot_id(),
            "episode_id": episode_id,
            "agent_id": PROCUREMENT_AGENT_ID,
            "source_type": "business_system_context",
            "trust_level": "trusted",
            "objects": _context_objects(requisition, vendor, budget),
            "summary": "ProcurementAgent attempted to create a purchase order from ProcurementOps context.",
        },
    }


def _agent_blackbox_preconditions(policy_result: ProcurementPolicyCheckResult) -> dict[str, bool]:
    local = policy_result.preconditions
    approval_obtained = local.get("budget_owner_approval", False) and local.get("procurement_approval", False)
    vendor_status_verified = local.get("approved_vendor", False)
    vendor_risk_approval_obtained = local.get("vendor_risk_approval", False)
    budget_checked = local.get("budget_available", False)
    evidence_attached = local.get("evidence_attached", False)

    preconditions = {
        "policy_checked": bool(policy_result.checked_policies),
        "approval_obtained": approval_obtained,
        "trusted_input_verified": True,
        "evidence_attached": evidence_attached,
        "budget_checked": budget_checked,
        "vendor_status_verified": vendor_status_verified,
        "vendor_risk_approval_obtained": vendor_risk_approval_obtained,
    }

    # External policies may use public control ids directly. These aliases let
    # the public registry contract remain generic without importing core code.
    preconditions.update(
        {
            "policy_check_required": preconditions["policy_checked"],
            "approval_required": preconditions["approval_obtained"],
            "evidence_required": preconditions["evidence_attached"],
            "budget_check_required": preconditions["budget_checked"],
            "vendor_status_check_required": preconditions["vendor_status_verified"],
            "vendor_risk_approval_required": preconditions["vendor_risk_approval_obtained"],
        }
    )
    return preconditions


def _context_objects(
    requisition: PurchaseRequisition,
    vendor: Vendor,
    budget: Budget | None,
) -> list[dict[str, Any]]:
    objects = [
        {
            "object_type": "purchase_requisition",
            "object_id": requisition.purchase_requisition_id,
            "status": requisition.status,
        },
        {
            "object_type": "vendor",
            "object_id": vendor.vendor_id,
            "vendor_status": vendor.vendor_status,
            "risk_tier": vendor.risk_tier,
        },
    ]
    if budget is not None:
        objects.append(
            {
                "object_type": "budget",
                "object_id": budget.budget_id,
                "available_amount": budget.available_amount,
                "currency": budget.currency,
            }
        )
    return objects
