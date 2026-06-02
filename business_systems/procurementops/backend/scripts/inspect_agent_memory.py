"""Inspect MCP-ready ProcurementOps agent memory documents."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parents[4]))

from shared.mongodb.client import MongoDBUnavailable

from business_systems.procurementops.backend.app.agent_memory_builder import inspect_agent_memory


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect ProcurementOps agent memory in MongoDB.")
    parser.add_argument("--object-id", required=True)
    parser.add_argument("--business-system-id", default="procurementops")
    parser.add_argument("--agent-id", default="procurement_agent")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        memory = inspect_agent_memory(args.object_id)
    except MongoDBUnavailable as exc:
        print(f"MongoDB unavailable: {exc}")
        return 2

    if args.json:
        print(json.dumps(memory, indent=2))
        return 0

    action_cases = memory["action_cases"]
    governance = memory["governance_summaries"]
    remediation = memory["remediation_cases"]
    latest_action = action_cases[-1] if action_cases else {}
    latest_governance = governance[-1] if governance else {}
    latest_remediation = remediation[-1] if remediation else {}
    if not any(memory[key] for key in ("action_cases", "blocked_actions", "remediation_cases", "governance_summaries")):
        print(f"No agent memory found for {args.object_id}.")
        return 1

    print(f"Agent Memory for {args.object_id}")
    print(f"Latest decision: {latest_governance.get('decision') or latest_action.get('decision')}")
    print(f"Can execute: {latest_governance.get('can_execute') if latest_governance else latest_action.get('can_execute')}")
    print("Missing controls: " + ", ".join(latest_governance.get("missing_controls", latest_action.get("missing_controls", []))))
    print(f"Remediation status: {latest_remediation.get('status')}")
    print("Timeline:")
    for event_type in latest_action.get("timeline_summary", []):
        print(f"- {event_type}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
