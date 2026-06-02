#!/usr/bin/env python3
"""Stripe-style guardrail wrapper pattern example.

This file does not import Stripe, does not require a Stripe API key, and does
not call Stripe. It shows the pre-execution guardrail pattern for any direct
API wrapper.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.examples import build_stripe_like_request


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Evaluate locally without external calls.")
    args = parser.parse_args()

    request = build_stripe_like_request()
    response = BlackBoxClient().evaluate_tool_attempt(request)

    print("Stripe-style guardrail example")
    print(f"Tool: {request.tool_attempt.tool_id}")
    print(f"Decision: {response.decision}")
    print(f"Can execute: {str(response.can_execute).lower()}")
    print(f"Recommended action: {response.recommended_action}")

    # if response.can_execute:
    #     # stripe.refunds.create(...)
    #     pass
    # else:
    #     print("Blocked by Agent BlackBox")

    if not response.can_execute:
        print("Blocked by Agent BlackBox")

    print("External call made: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
