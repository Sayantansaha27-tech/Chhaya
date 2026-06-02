"""Read a saved FailureReport by episode ID."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.investigator.investigation_storage import InvestigationStorageError, load_failure_report


def _print_summary(report) -> None:
    print("Failure report found.")
    print(f"Episode: {report.episode_id}")
    print(f"Failure ID: {report.failure_id}")
    print(f"Status: {report.investigation_status}")
    print(f"Mode: {report.investigation_mode}")
    print(f"Primary failure type: {report.primary_failure_type}")
    print(f"Severity: {report.severity}")
    print(f"Policy violated: {report.policy_violated.policy_id}")
    print(f"Tool involved: {report.tool_involved.tool_id}")
    print(f"Ready for patch generation: {str(report.ready_for_patch_generation).lower()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a saved FailureReport.")
    parser.add_argument("episode_id", help="Episode ID to read, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        report = load_failure_report(args.episode_id)
    except InvestigationStorageError as exc:
        print(f"Failure report read failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(report.model_dump(mode="json"), indent=2))
    else:
        _print_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

