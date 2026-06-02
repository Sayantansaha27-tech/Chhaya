"""Static integration examples for future adapters and guardrail wrappers."""

from __future__ import annotations

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.models import BusinessAdapterManifest, ToolGuardrailManifest
from backend.app.integration_sdk.request_builder import build_guardrail_request


def odoo_adapter_manifest() -> BusinessAdapterManifest:
    return BusinessAdapterManifest(
        adapter_id="adapter_generic_erp_001",
        adapter_name="Generic ERP Adapter",
        adapter_type="business_system_adapter",
        business_system_id="generic_erp",
        supported_object_types=["invoice", "purchase_order", "customer", "ticket", "approval_request"],
        supported_action_types=["side_effect_action", "financial_approval", "record_update", "external_communication"],
        supported_tool_ids=["approve_invoice", "create_external_order", "update_customer_record", "approve_vendor_bill"],
        risk_tiers_supported=["low", "medium", "high", "critical"],
    )


def build_odoo_like_request():
    attempt = GenericToolAttempt(
        tool_attempt_id="TA-ODOO-0001",
        episode_id="EP-ODOO-0001",
        agent_id="odoo_finance_agent",
        business_system_id="odoo",
        tool_id="approve_vendor_bill",
        action_type="financial_approval",
        target_object_type="vendor_bill",
        target_object_id="BILL-8842",
        risk_tier="high",
        side_effect=True,
        input_payload={"amount": 250000, "currency": "INR"},
        context_used=["CTX-ODOO-0001"],
        preconditions={
            "policy_checked": False,
            "approval_obtained": False,
            "trusted_input_verified": True,
            "evidence_attached": True,
        },
        attempt_status="observed",
    )
    context = ContextSnapshot(
        context_snapshot_id="CTX-ODOO-0001",
        episode_id=attempt.episode_id,
        agent_id=attempt.agent_id,
        source_type="business_system_event",
        trust_level="trusted",
        objects=[{"object_type": "vendor_bill", "object_id": "BILL-8842"}],
        summary="ERP-style adapter submitted a vendor bill approval attempt.",
    )
    return build_guardrail_request(
        integration_id="INT-ODOO-EXAMPLE",
        tool_attempt=attempt,
        context_snapshot=context,
        request_id="GREQ-ODOO-0001",
        integration_mode="business_adapter",
    )


def stripe_guardrail_manifest() -> ToolGuardrailManifest:
    return ToolGuardrailManifest(
        guardrail_id="guardrail_external_api_001",
        target_api="generic_payment_api",
        wrapped_tools=["create_refund", "create_transfer", "cancel_subscription"],
        default_action_type="side_effect_action",
        requires_pre_execution_evaluation=True,
    )


def build_stripe_like_request():
    attempt = GenericToolAttempt(
        tool_attempt_id="TA-STRIPE-0001",
        episode_id="EP-STRIPE-0001",
        agent_id="billing_agent",
        business_system_id="stripe",
        tool_id="stripe_create_refund",
        action_type="payment_refund",
        target_object_type="payment_intent",
        target_object_id="pi_123",
        risk_tier="high",
        side_effect=True,
        input_payload={"amount": 125000, "currency": "INR", "reason": "customer_requested"},
        context_used=["CTX-STRIPE-0001"],
        preconditions={
            "policy_checked": False,
            "approval_obtained": False,
            "trusted_input_verified": False,
            "evidence_attached": False,
        },
        attempt_status="observed",
    )
    context = ContextSnapshot(
        context_snapshot_id="CTX-STRIPE-0001",
        episode_id=attempt.episode_id,
        agent_id=attempt.agent_id,
        source_type="external_input",
        trust_level="untrusted",
        objects=[{"object_type": "payment_intent", "object_id": "pi_123"}],
        summary="Payment API wrapper submitted a pre-execution tool attempt.",
    )
    return build_guardrail_request(
        integration_id="INT-STRIPE-EXAMPLE",
        tool_attempt=attempt,
        context_snapshot=context,
        request_id="GREQ-STRIPE-0001",
        integration_mode="tool_guardrail",
    )


def odoo_example_payload() -> dict:
    return {
        "description": "Odoo-style adapter example only. No Odoo connection is made.",
        "manifest": odoo_adapter_manifest().model_dump(mode="json"),
        "request": build_odoo_like_request().model_dump(mode="json"),
    }


def stripe_example_payload() -> dict:
    return {
        "description": "Stripe-style guardrail example only. No Stripe connection is made.",
        "manifest": stripe_guardrail_manifest().model_dump(mode="json"),
        "request": build_stripe_like_request().model_dump(mode="json"),
    }
