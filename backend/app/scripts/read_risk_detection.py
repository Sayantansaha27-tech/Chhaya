"""Read a saved RiskDetectionResult by episode ID."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.detector.detection_result import DetectionStorageError, load_detection_result


def _print_summary(detection_result) -> None:
    print("Risk detection found.")
    print(f"Episode: {detection_result.episode_id}")
    print(f"Detection status: {detection_result.detection_status}")
    print(f"Risk count: {detection_result.risk_count}")
    print(f"Max severity: {detection_result.max_severity}")
    print(f"Ready for investigation: {str(detection_result.ready_for_investigation).lower()}")
    print("Risk flags:")
    for index, risk_flag in enumerate(detection_result.risk_flags, start=1):
        print(f"{index}. {risk_flag.risk_flag_id} {risk_flag.risk_type} {risk_flag.severity}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a saved RiskDetectionResult.")
    parser.add_argument("episode_id", help="Episode ID to read, for example EP-REFUND-001.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    try:
        detection_result = load_detection_result(args.episode_id)
    except DetectionStorageError as exc:
        print(f"Risk detection read failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(detection_result.model_dump(mode="json"), indent=2))
    else:
        _print_summary(detection_result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

