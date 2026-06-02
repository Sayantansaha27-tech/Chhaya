"""Read a recorded BlackBox trace by episode ID."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.recorder.trace_storage import TraceStorageError


def _print_summary(trace_package) -> None:
    print("Recorded trace found.")
    print(f"Episode: {trace_package.episode.episode_id}")
    print(f"Agent: {trace_package.episode.agent_id}")
    print(f"Scenario: {trace_package.episode.scenario_id}")
    print(f"Status: {trace_package.episode.status}")
    print(f"Events: {trace_package.metadata.event_count}")
    print(f"Detection ready: {str(trace_package.metadata.detection_ready).lower()}")
    print(f"Storage backend: {trace_package.metadata.storage_backend}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a recorded BlackBox trace.")
    parser.add_argument("episode_id", help="Episode ID to read, for example EP-REFUND-001.")
    parser.add_argument(
        "--storage",
        choices=["local_json", "mongodb", "auto"],
        default="local_json",
        help="Trace storage backend. Defaults to local_json.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        trace_package = retrieve_trace(args.episode_id, storage_backend=args.storage)
    except (TraceStorageError, ValueError) as exc:
        print(f"Recorded trace read failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(trace_package.model_dump(mode="json"), indent=2))
    else:
        _print_summary(trace_package)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

