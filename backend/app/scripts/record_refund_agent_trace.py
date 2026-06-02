"""Run the RefundAgent simulation and record its trace with BlackBox Recorder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.data.validate_seed import SeedValidationError
from backend.app.recorder.blackbox_recorder import TraceValidationError, record_and_package
from backend.app.recorder.trace_storage import TraceStorageError
from backend.app.recorder.trace_validator import validate_trace
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


def _run_simulation():
    context = load_refund_prompt_injection_context()
    decision = simulate_refund_agent_decision(context)
    return build_refund_episode_trace(context, decision)


def _print_summary(recorded_trace, trace_package) -> None:
    print("BlackBox Recorder started.")
    print("Running RefundAgent simulation...")
    print(f"Episode produced: {recorded_trace.episode_id}")
    print(f"Events produced: {recorded_trace.event_count}")
    print("Validating trace...")
    print("Validation passed.")
    print("Recording trace...")
    print(f"Storage backend: {recorded_trace.storage_backend}")
    if recorded_trace.storage_path:
        print(f"Saved to: {recorded_trace.storage_path}")
    print("Trace package:")
    print(f"Episode: {trace_package.episode.episode_id}")
    print(f"Status: {trace_package.episode.status}")
    print(f"Events: {trace_package.metadata.event_count}")
    print(f"Detection ready: {str(trace_package.metadata.detection_ready).lower()}")
    print("BlackBox Recorder completed.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record the deterministic RefundAgent trace.")
    parser.add_argument(
        "--storage",
        choices=["local_json", "mongodb", "auto"],
        default="local_json",
        help="Trace storage backend. Defaults to local_json.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        simulation_result = _run_simulation()
        validation = validate_trace(simulation_result.episode, simulation_result.events)
        if not validation.is_valid:
            raise TraceValidationError(validation.errors)
        recorded_trace, trace_package = record_and_package(
            simulation_result.episode,
            simulation_result.events,
            storage_backend=args.storage,
        )
    except SeedValidationError as exc:
        print("BlackBox Recorder failed: seed data is inconsistent.", file=sys.stderr)
        for error in exc.errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    except (TraceValidationError, TraceStorageError, ValueError) as exc:
        print(f"BlackBox Recorder failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "recorded_trace": recorded_trace.model_dump(mode="json"),
                    "trace_package": trace_package.model_dump(mode="json"),
                },
                indent=2,
            )
        )
    else:
        _print_summary(recorded_trace, trace_package)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

