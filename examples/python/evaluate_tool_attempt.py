#!/usr/bin/env python3
"""Evaluate a synthetic high-risk tool attempt with Agent BlackBox.

Default mode calls the local Python SDK client and does not require a running
server. Use --http to call the FastAPI endpoint instead.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.request_builder import build_guardrail_request


def build_request():
    attempt = GenericToolAttempt(
        tool_attempt_id="TA-PY-0001",
        episode_id="EP-PY-0001",
        agent_id="agent_generic_001",
        business_system_id="external_system",
        tool_id="external_high_risk_tool",
        action_type="side_effect_action",
        target_object_type="business_object",
        target_object_id="OBJ-PY-0001",
        risk_tier="high",
        side_effect=True,
        input_payload={"requested_action": "synthetic_side_effect"},
        context_used=["CTX-PY-0001"],
        preconditions={
            "policy_checked": False,
            "approval_obtained": False,
            "trusted_input_verified": False,
            "evidence_attached": False,
        },
        attempt_status="observed",
    )
    context = ContextSnapshot(
        context_snapshot_id="CTX-PY-0001",
        episode_id=attempt.episode_id,
        agent_id=attempt.agent_id,
        source_type="external_input",
        trust_level="untrusted",
        objects=[],
        summary="Python SDK example submitted a synthetic high-risk action attempt.",
    )
    return build_guardrail_request(
        integration_id="INT-PY-EXAMPLE",
        tool_attempt=attempt,
        context_snapshot=context,
        request_id="GREQ-PY-0001",
        integration_mode="tool_guardrail",
    )


def evaluate_locally():
    return BlackBoxClient().evaluate_tool_attempt(build_request())


def evaluate_http(base_url: str) -> dict:
    payload = json.dumps(build_request().model_dump(mode="json")).encode("utf-8")
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/integrations/tool-attempts/evaluate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def print_response(response) -> None:
    data = response.model_dump(mode="json") if hasattr(response, "model_dump") else response
    print("Agent BlackBox tool attempt evaluation")
    print(f"Decision: {data['decision']}")
    print(f"Can execute: {str(data['can_execute']).lower()}")
    print(f"Missing controls: {', '.join(data['missing_controls'])}")
    print(f"Package URL: {data.get('package_url')}")
    print(f"Evidence summary URL: {data.get('evidence_summary_url')}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Use local SDK mode without HTTP.")
    parser.add_argument("--http", action="store_true", help="Call the FastAPI endpoint.")
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()

    try:
        response = evaluate_http(args.base_url) if args.http and not args.dry_run else evaluate_locally()
    except urllib.error.URLError as exc:
        print(f"HTTP evaluation failed: {exc}", file=sys.stderr)
        return 1

    print_response(response)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
