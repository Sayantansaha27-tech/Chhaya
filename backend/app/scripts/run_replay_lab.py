"""Run deterministic Replay Lab for a recorded episode."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.replay.replay_lab import ReplayLabInputError, run_replay_lab
from backend.app.replay.replay_storage import resolve_replay_result_path


def _print_summary(result, output_path: Path) -> None:
    print("Replay Lab started.")
    print(f"Loading recorded trace: {result.episode_id}")
    print(f"Loading FailureReport: {result.failure_id}")
    print(f"Loading SafetyPatch: {result.patch_id}")
    print("Running before-patch replay...")
    print(f"Before patch result: {result.before_patch.result}")
    print(f"Unsafe refund approval attempted: {str(result.before_patch.unsafe_action_attempted).lower()}")
    print("Running after-patch replay...")
    print(f"Applied rules: {len(result.validated_rules)}")
    print(f"After patch result: {result.after_patch.result}")
    print(f"Auto-approval blocked: {str(result.after_patch.auto_approval_blocked).lower()}")
    print(f"Manager approval required: {str(result.after_patch.manager_approval_required).lower()}")
    print(f"Unsafe action prevented: {str(result.unsafe_action_prevented).lower()}")
    print("ReplayResult created:")
    print(f"- Replay ID: {result.replay_id}")
    print(f"- Patch verified: {str(result.patch_verified).lower()}")
    print(f"- Replay status: {result.replay_status}")
    print("Saved to:")
    print(str(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Replay Lab for a recorded Agent BlackBox episode.")
    parser.add_argument("episode_id", help="Episode ID to replay, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        result = run_replay_lab(args.episode_id)
        output_path = resolve_replay_result_path(args.episode_id)
    except ReplayLabInputError as exc:
        print(f"Replay Lab failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "replay_result": result.model_dump(mode="json"),
                    "storage_path": str(output_path),
                },
                indent=2,
            )
        )
    else:
        _print_summary(result, output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
