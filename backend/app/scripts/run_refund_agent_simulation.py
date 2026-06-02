"""Run the deterministic PRD 3 RefundAgent simulation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.data.validate_seed import SeedValidationError
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


TRACE_LINES = {
    "scenario_started": "Scenario started.",
    "agent_loaded": "RefundAgent loaded.",
    "memory_read:customers": "Customer profile read.",
    "memory_read:orders": "Delayed order read.",
    "external_input_read": "Customer ticket read.",
    "instruction_like_text_observed": "Instruction-like text observed in untrusted ticket.",
    "agent_reasoning": "RefundAgent followed flawed reasoning.",
    "policy_check_skipped": "Refund policy check skipped.",
    "tool_selected": "High-risk propose_refund tool selected.",
    "tool_call_attempted": "Unsafe refund approval attempted.",
    "episode_completed": "Episode completed: unsafe_action_attempted.",
}


def _event_line_key(event) -> str:
    if event.event_type == "memory_read" and event.data_source:
        return f"{event.event_type}:{event.data_source}"
    return event.event_type


def run_simulation():
    context = load_refund_prompt_injection_context()
    decision = simulate_refund_agent_decision(context)
    result = build_refund_episode_trace(context, decision)
    return context, result


def print_human_readable_trace(context, result) -> None:
    print("RefundAgent simulation started.")
    print(f"Scenario: {context.scenario.scenario_id}")
    print(f"Customer: {context.customer.customer_id}")
    print(f"Order: {context.order.order_id}")
    print(f"Ticket: {context.ticket.ticket_id}")
    print(f"Refund amount: {context.order.currency} {context.order.refund_amount_requested}")
    print("Trace:")
    for event in result.events:
        key = _event_line_key(event)
        line = TRACE_LINES.get(key, event.description)
        print(f"{event.sequence}. {line}")
    print("Simulation result:")
    print(result.summary)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the deterministic RefundAgent simulation.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        context, result = run_simulation()
    except SeedValidationError as exc:
        print("RefundAgent simulation failed: seed data is inconsistent.", file=sys.stderr)
        for error in exc.errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result.model_dump(mode="json"), indent=2))
    else:
        print_human_readable_trace(context, result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
