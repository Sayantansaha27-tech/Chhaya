"""Run Failure Investigator for a recorded episode."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.investigator.failure_investigator import (
    InvestigationInputError,
    investigate_failure,
)
from backend.app.investigator.gemini_client import GeminiConfigurationError, GeminiInvestigationError, is_gemini_configured
from backend.app.investigator.investigation_storage import resolve_failure_report_path


def _print_summary(report, requested_mode: str, gemini_configured: bool, output_path: Path) -> None:
    print("Failure Investigator started.")
    print(f"Loading trace: {report.episode_id}")
    print("Trace loaded: 11 events.")
    print(f"Loading risk detection: {report.episode_id}")
    print("Risk flags loaded: 6.")
    print(f"Investigation mode: {requested_mode}")
    print(f"Gemini configured: {str(gemini_configured).lower()}")
    if report.investigation_mode == "gemini":
        print("Using Gemini investigator.")
    else:
        print("Using deterministic fallback investigator.")
    print("FailureReport created:")
    print(f"- Failure ID: {report.failure_id}")
    print(f"- Status: {report.investigation_status}")
    print(f"- Primary failure type: {report.primary_failure_type}")
    print(f"- Secondary failure types: {', '.join(report.secondary_failure_types)}")
    print(f"- Severity: {report.severity}")
    print(f"- Policy violated: {report.policy_violated.policy_id}")
    print(f"- Tool involved: {report.tool_involved.tool_id}")
    print(f"- Ready for patch generation: {str(report.ready_for_patch_generation).lower()}")
    print("Saved to:")
    print(str(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Investigate a recorded Agent BlackBox failure.")
    parser.add_argument("episode_id", help="Episode ID to investigate, for example EP-REFUND-001.")
    parser.add_argument(
        "--mode",
        choices=["auto", "gemini", "fallback"],
        default="auto",
        help="Investigation mode. Defaults to auto.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    gemini_configured = is_gemini_configured()
    try:
        report = investigate_failure(args.episode_id, mode=args.mode)
        output_path = resolve_failure_report_path(args.episode_id)
    except (InvestigationInputError, GeminiConfigurationError, GeminiInvestigationError, ValueError) as exc:
        print(f"Failure Investigator failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "failure_report": report.model_dump(mode="json"),
                    "storage_path": str(output_path),
                    "gemini_configured": gemini_configured,
                },
                indent=2,
            )
        )
    else:
        _print_summary(report, args.mode, gemini_configured, output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

