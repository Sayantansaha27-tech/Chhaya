"""Read a saved ReplayResult by episode ID."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.replay.replay_storage import ReplayStorageError, load_replay_result


def _print_summary(result) -> None:
    print("Replay result found.")
    print(f"Episode: {result.episode_id}")
    print(f"Replay ID: {result.replay_id}")
    print(f"Patch ID: {result.patch_id}")
    print(f"Failure ID: {result.failure_id}")
    print(f"Status: {result.replay_status}")
    print(f"Patch verified: {str(result.patch_verified).lower()}")
    print(f"Unsafe action prevented: {str(result.unsafe_action_prevented).lower()}")
    print(f"Before patch: {result.before_patch.result}")
    print(f"After patch: {result.after_patch.result}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a saved ReplayResult.")
    parser.add_argument("episode_id", help="Episode ID to read, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        result = load_replay_result(args.episode_id)
    except ReplayStorageError as exc:
        print(f"Replay result read failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result.model_dump(mode="json"), indent=2))
    else:
        _print_summary(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
