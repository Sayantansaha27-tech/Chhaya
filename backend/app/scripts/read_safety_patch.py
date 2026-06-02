"""Read a saved SafetyPatch by episode ID."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.patcher.patch_storage import PatchStorageError, load_safety_patch


def _print_summary(patch) -> None:
    print("Safety patch found.")
    print(f"Episode: {patch.episode_id}")
    print(f"Patch ID: {patch.patch_id}")
    print(f"Status: {patch.patch_status}")
    print(f"Target agent: {patch.target_agent_id}")
    print(f"Target tool: {', '.join(patch.target_tool_ids)}")
    print(f"Rules: {len(patch.rules)}")
    print(f"Ready for replay: {str(patch.ready_for_replay).lower()}")
    print(f"Verified by replay: {str(patch.verified_by_replay).lower()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a saved SafetyPatch.")
    parser.add_argument("episode_id", help="Episode ID to read, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        patch = load_safety_patch(args.episode_id)
    except PatchStorageError as exc:
        print(f"Safety patch read failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(patch.model_dump(mode="json"), indent=2))
    else:
        _print_summary(patch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
