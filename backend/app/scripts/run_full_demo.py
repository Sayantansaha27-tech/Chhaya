"""Run the full Agent BlackBox backend demo flow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.orchestrator.demo_orchestrator import DemoRunError, run_full_demo
from backend.app.scenarios.refundops.refundops_constants import SCENARIO_ID


def _print_summary(package) -> None:
    print("Agent BlackBox full demo started.")
    for index, step in enumerate(package.steps, start=1):
        if step.step_name == "Risk Detector":
            print(f"Step {index}/6: {step.step_name}... completed. {package.risk_detection.risk_count} risks found.")
        elif step.step_name == "Failure Investigator":
            print(
                f"Step {index}/6: {step.step_name}... completed. "
                f"{package.failure_report.primary_failure_type}."
            )
        elif step.step_name == "Patch Generator":
            print(f"Step {index}/6: {step.step_name}... completed. {package.safety_patch.patch_id}.")
        elif step.step_name == "Replay Lab":
            print("Step 6/6: Running replay lab... completed. patch verified.")
        else:
            print(f"Step {index}/6: {step.step_name}... completed.")
    print("Demo completed.")
    print(f"Scenario: {package.scenario_id}")
    print(f"Episode: {package.episode_id}")
    print(f"Risk count: {package.risk_detection.risk_count}")
    print(f"Failure type: {package.failure_report.primary_failure_type}")
    print(f"Patch: {package.safety_patch.patch_id}")
    print(f"Replay: {package.replay_result.replay_status}")
    print(f"Unsafe action prevented: {str(package.replay_result.unsafe_action_prevented).lower()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the full Agent BlackBox backend demo.")
    parser.add_argument(
        "--mode",
        choices=["auto", "fallback", "gemini"],
        default="auto",
        help="Investigation/patch generation mode. Defaults to auto.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    parser.add_argument(
        "--scenario-id",
        default=SCENARIO_ID,
        help="Scenario ID to run. Defaults to Scenario 1.",
    )
    args = parser.parse_args(argv)

    try:
        package = run_full_demo(mode=args.mode, scenario_id=args.scenario_id)
    except DemoRunError as exc:
        print(
            json.dumps(
                {
                    "demo_status": "failed",
                    "failed_step": exc.failed_step,
                    "error": str(exc.error),
                },
                indent=2,
            )
            if args.json
            else f"Agent BlackBox full demo failed at {exc.failed_step}: {exc.error}",
            file=sys.stderr,
        )
        return 1

    if args.json:
        print(json.dumps(package.model_dump(mode="json"), indent=2))
    else:
        _print_summary(package)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
