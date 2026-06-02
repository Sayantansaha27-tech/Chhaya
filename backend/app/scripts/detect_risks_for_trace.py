"""Run deterministic Risk Detector against a recorded TracePackage."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.detector.detection_result import save_detection_result
from backend.app.detector.risk_detector import TraceNotDetectionReadyError, detect_risks
from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.recorder.trace_storage import TraceStorageError


SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def _print_summary(detection_result, output_path: Path) -> None:
    print("Risk Detector started.")
    print(f"Loading recorded trace: {detection_result.episode_id}")
    print("Trace loaded.")
    print("Detection ready: true")
    print("Running deterministic detection rules...")
    print(f"Detected {detection_result.risk_count} risk flags.")
    print("Risk summary:")
    for risk_flag in sorted(detection_result.risk_flags, key=lambda flag: SEVERITY_ORDER[flag.severity]):
        print(f"- {risk_flag.severity.upper()}: {risk_flag.title}")
    print("Saved detection result:")
    print(str(output_path))
    print(f"Ready for investigation: {str(detection_result.ready_for_investigation).lower()}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run deterministic Risk Detector for a recorded trace.")
    parser.add_argument("episode_id", help="Episode ID to inspect, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        trace_package = retrieve_trace(args.episode_id)
        detection_result = detect_risks(trace_package)
        output_path = save_detection_result(detection_result)
    except (TraceStorageError, TraceNotDetectionReadyError) as exc:
        print(f"Risk Detector failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "detection_result": detection_result.model_dump(mode="json"),
                    "storage_path": str(output_path),
                },
                indent=2,
            )
        )
    else:
        _print_summary(detection_result, output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

