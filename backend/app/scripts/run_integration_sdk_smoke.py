"""Run Integration SDK smoke checks for both supported modes."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.examples import build_odoo_like_request, build_stripe_like_request


def run_smoke() -> dict:
    client = BlackBoxClient()
    business_response = client.evaluate_tool_attempt(build_odoo_like_request())
    guardrail_response = client.evaluate_tool_attempt(build_stripe_like_request())
    return {
        "business_adapter_mode": business_response,
        "tool_guardrail_mode": guardrail_response,
    }


def _print_summary(result: dict) -> None:
    business = result["business_adapter_mode"]
    guardrail = result["tool_guardrail_mode"]
    print("Integration SDK smoke completed.")
    print("Business Adapter Mode:")
    print("- source: generic_erp")
    print("- action: approve_vendor_bill")
    print(f"- decision: {business.decision}")
    print(f"- can_execute: {str(business.can_execute).lower()}")
    print("Tool Guardrail Mode:")
    print("- source: generic_payment_api")
    print("- action: stripe_create_refund")
    print(f"- decision: {guardrail.decision}")
    print(f"- can_execute: {str(guardrail.can_execute).lower()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Agent BlackBox Integration SDK smoke checks.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    result = run_smoke()
    if args.json:
        print(json.dumps({key: value.model_dump(mode="json") for key, value in result.items()}, indent=2))
    else:
        _print_summary(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
