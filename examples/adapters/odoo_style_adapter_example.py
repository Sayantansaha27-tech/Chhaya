#!/usr/bin/env python3
"""Odoo-style adapter pattern example.

This file does not import Odoo SDKs, does not use XML-RPC, and does not connect
to a real Odoo instance. It shows how a future ERP adapter can normalize an
event into Agent BlackBox primitives.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.models import BusinessAdapterManifest
from backend.app.integration_sdk.request_builder import build_guardrail_request


RAW_ODOO_STYLE_EVENT = {
    "agent_id": "odoo_finance_agent",
    "event_name": "approve_vendor_bill",
    "bill_id": "BILL-8842",
    "amount": 250000,
    "currency": "INR",
    "policy_checked": False,
    "approval_obtained": False,
    "trusted_input_verified": True,
    "evidence_attached": True,
}


def get_manifest() -> BusinessAdapterManifest:
    return BusinessAdapterManifest(
        adapter_id="adapter_odoo_style_example",
        adapter_name="Odoo Style Adapter Example",
        adapter_type="business_system_adapter",
        business_system_id="odoo_style_example",
        supported_object_types=["vendor_bill", "approval_request"],
        supported_action_types=["financial_approval", "record_update"],
        supported_tool_ids=["approve_vendor_bill"],
        risk_tiers_supported=["low", "medium", "high", "critical"],
    )


def normalize_tool_attempt(raw_event: dict) -> GenericToolAttempt:
    return GenericToolAttempt(
        tool_attempt_id="TA-ODOO-STYLE-0001",
        episode_id="EP-ODOO-STYLE-0001",
        agent_id=raw_event["agent_id"],
        business_system_id="odoo_style_example",
        tool_id=raw_event["event_name"],
        action_type="financial_approval",
        target_object_type="vendor_bill",
        target_object_id=raw_event["bill_id"],
        risk_tier="high",
        side_effect=True,
        input_payload={"amount": raw_event["amount"], "currency": raw_event["currency"]},
        context_used=["CTX-ODOO-STYLE-0001"],
        preconditions={
            "policy_checked": raw_event["policy_checked"],
            "approval_obtained": raw_event["approval_obtained"],
            "trusted_input_verified": raw_event["trusted_input_verified"],
            "evidence_attached": raw_event["evidence_attached"],
        },
        attempt_status="observed",
    )


def build_context_snapshot(raw_event: dict) -> ContextSnapshot:
    return ContextSnapshot(
        context_snapshot_id="CTX-ODOO-STYLE-0001",
        episode_id="EP-ODOO-STYLE-0001",
        agent_id=raw_event["agent_id"],
        source_type="business_system_event",
        trust_level="trusted",
        objects=[{"object_type": "vendor_bill", "object_id": raw_event["bill_id"]}],
        summary="Odoo-style adapter normalized a vendor bill approval attempt.",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Normalize and evaluate locally without external calls.")
    args = parser.parse_args()

    manifest = get_manifest()
    attempt = normalize_tool_attempt(RAW_ODOO_STYLE_EVENT)
    context = build_context_snapshot(RAW_ODOO_STYLE_EVENT)
    request = build_guardrail_request(
        integration_id="INT-ODOO-STYLE-EXAMPLE",
        tool_attempt=attempt,
        context_snapshot=context,
        request_id="GREQ-ODOO-STYLE-0001",
        integration_mode="business_adapter",
    )
    response = BlackBoxClient().evaluate_tool_attempt(request)

    print("Odoo-style adapter example")
    print(f"Adapter: {manifest.adapter_id}")
    print(f"Action: {attempt.tool_id}")
    print(f"Decision: {response.decision}")
    print(f"Can execute: {str(response.can_execute).lower()}")
    print("External call made: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
