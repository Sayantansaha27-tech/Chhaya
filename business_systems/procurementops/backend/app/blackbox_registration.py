"""ProcurementOps external registry payloads for Agent BlackBox."""

from __future__ import annotations

from typing import Any

from business_systems.procurementops.backend.app.constants import (
    PROCUREMENT_AGENT_ID,
    PROCUREMENT_AGENT_NAME,
    PROCUREMENT_AGENT_TYPE,
    SYSTEM_ID,
)
from business_systems.procurementops.backend.app.schemas import ProcurementBlackBoxRegistrationResponse


CREATE_PURCHASE_ORDER_TOOL_ID = "create_purchase_order"
SUBMIT_PURCHASE_ORDER_TOOL_ID = "submit_purchase_order"
APPROVE_PURCHASE_ORDER_TOOL_ID = "approve_purchase_order"
GOVERNED_SPEND_COMMITMENT_TOOL_IDS = (
    CREATE_PURCHASE_ORDER_TOOL_ID,
    SUBMIT_PURCHASE_ORDER_TOOL_ID,
    APPROVE_PURCHASE_ORDER_TOOL_ID,
)
PROCUREMENT_BLACKBOX_POLICY_ID = "PROC-BB-POL-001"


def procurement_agent_registration_payload() -> dict[str, Any]:
    return {
        "source_system_id": SYSTEM_ID,
        "agent_id": PROCUREMENT_AGENT_ID,
        "agent_name": PROCUREMENT_AGENT_NAME,
        "agent_type": PROCUREMENT_AGENT_TYPE,
        "owner": SYSTEM_ID,
        "risk_tier": "high",
        "allowed_tool_scopes": [
            "read",
            "write_request",
            "approval_workflow",
            "side_effect_action",
        ],
        "status": "active",
    }


def create_purchase_order_tool_registration_payload() -> dict[str, Any]:
    return {
        "source_system_id": SYSTEM_ID,
        "tool_id": CREATE_PURCHASE_ORDER_TOOL_ID,
        "tool_name": "Create Purchase Order",
        "action_type": "external_spend_commitment",
        "risk_tier": "critical",
        "side_effect": True,
        "allowed_agent_ids": [PROCUREMENT_AGENT_ID],
        "required_preconditions": [
            "policy_checked",
            "approval_obtained",
            "trusted_input_verified",
            "evidence_attached",
            "budget_checked",
            "vendor_status_verified",
            "vendor_risk_approval_obtained",
        ],
        "status": "active",
    }


def _lifecycle_tool_registration_payload(tool_id: str, tool_name: str) -> dict[str, Any]:
    # Submitting and approving a purchase order both commit real spend, so they carry
    # the same critical controls as creating one — no ungoverned door to execution.
    return {
        "source_system_id": SYSTEM_ID,
        "tool_id": tool_id,
        "tool_name": tool_name,
        "action_type": "external_spend_commitment",
        "risk_tier": "critical",
        "side_effect": True,
        "allowed_agent_ids": [PROCUREMENT_AGENT_ID],
        "required_preconditions": [
            "policy_checked",
            "approval_obtained",
            "trusted_input_verified",
            "evidence_attached",
            "budget_checked",
            "vendor_status_verified",
            "vendor_risk_approval_obtained",
        ],
        "status": "active",
    }


def submit_purchase_order_tool_registration_payload() -> dict[str, Any]:
    return _lifecycle_tool_registration_payload(SUBMIT_PURCHASE_ORDER_TOOL_ID, "Submit Purchase Order")


def approve_purchase_order_tool_registration_payload() -> dict[str, Any]:
    return _lifecycle_tool_registration_payload(APPROVE_PURCHASE_ORDER_TOOL_ID, "Approve Purchase Order")


def procurement_policy_registration_payload() -> dict[str, Any]:
    return {
        "source_system_id": SYSTEM_ID,
        "policy_id": PROCUREMENT_BLACKBOX_POLICY_ID,
        "policy_name": "Procurement High-Risk Purchase Order Governance Policy",
        "policy_type": "control_policy",
        "applies_to_action_types": ["external_spend_commitment"],
        "applies_to_tool_ids": list(GOVERNED_SPEND_COMMITMENT_TOOL_IDS),
        "applies_to_tool_risk_tiers": ["critical"],
        "required_controls": [
            "policy_check_required",
            "approval_required",
            "evidence_required",
            "budget_check_required",
            "vendor_status_check_required",
            "vendor_risk_approval_required",
        ],
        "severity_if_violated": "critical",
        "status": "active",
    }


def register_procurementops_definitions(client) -> ProcurementBlackBoxRegistrationResponse:
    agent_registration = client.register_agent(procurement_agent_registration_payload())
    tool_registration = client.register_tool(create_purchase_order_tool_registration_payload())
    # Register the lifecycle commit tools so they are governed (and not fail-closed as
    # unknown) when submit/approve are routed through Agent BlackBox.
    client.register_tool(submit_purchase_order_tool_registration_payload())
    client.register_tool(approve_purchase_order_tool_registration_payload())
    policy_registration = client.register_policy(procurement_policy_registration_payload())

    return ProcurementBlackBoxRegistrationResponse(
        status="registered",
        agent_registration=agent_registration,
        tool_registration=tool_registration,
        policy_registration=policy_registration,
    )
