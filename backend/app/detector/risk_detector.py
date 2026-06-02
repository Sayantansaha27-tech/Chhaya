"""Deterministic Risk Detector orchestration."""

from __future__ import annotations

from backend.app.data.schemas import RiskDetectionResult, TracePackage
from backend.app.detector.detection_result import build_detection_result
from backend.app.detector.detection_rules import ENABLED_RULE_FUNCTIONS


class TraceNotDetectionReadyError(ValueError):
    """Raised when a trace package is not ready for deterministic risk detection."""


def detect_risks(trace_package: TracePackage) -> RiskDetectionResult:
    """Run deterministic rules over a recorded TracePackage."""

    if not trace_package.metadata.detection_ready:
        raise TraceNotDetectionReadyError(
            f"TracePackage is not detection-ready for episode {trace_package.episode.episode_id}."
        )

    risk_flags = []
    for rule_function in ENABLED_RULE_FUNCTIONS:
        risk_flag = rule_function(trace_package)
        if risk_flag is not None:
            risk_flags.append(risk_flag)

    return build_detection_result(
        episode_id=trace_package.episode.episode_id,
        risk_flags=risk_flags,
        source_trace_package=trace_package.episode.episode_id,
    )
