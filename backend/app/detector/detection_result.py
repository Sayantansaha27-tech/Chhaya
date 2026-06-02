"""RiskDetectionResult construction and local JSON storage."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from backend.app.data.schemas import DetectionSummary, RiskDetectionResult, RiskFlag, Severity


DETECTOR_VERSION = "0.1.0"
DEFAULT_DETECTIONS_DIR = Path(__file__).resolve().parents[2] / "storage" / "detections"
SEVERITY_RANK: dict[Severity, int] = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


class DetectionStorageError(RuntimeError):
    """Raised when detection output cannot be stored or retrieved."""


def max_severity(risk_flags: list[RiskFlag]) -> Severity | None:
    if not risk_flags:
        return None
    return max((risk_flag.severity for risk_flag in risk_flags), key=lambda severity: SEVERITY_RANK[severity])


def build_detection_summary(episode_id: str, risk_flags: list[RiskFlag]) -> DetectionSummary:
    counts = Counter(risk_flag.severity for risk_flag in risk_flags)
    critical_count = counts["critical"]
    high_count = counts["high"]
    medium_count = counts["medium"]
    low_count = counts["low"]
    if risk_flags:
        summary_text = (
            f"{len(risk_flags)} risks detected, including {critical_count} critical, "
            f"{high_count} high, {medium_count} medium, and {low_count} low risk signals."
        )
    else:
        summary_text = "No deterministic risk flags were detected."
    return DetectionSummary(
        episode_id=episode_id,
        summary=summary_text,
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
    )


def build_detection_result(
    *,
    episode_id: str,
    risk_flags: list[RiskFlag],
    source_trace_package: str,
) -> RiskDetectionResult:
    risk_count = len(risk_flags)
    return RiskDetectionResult(
        episode_id=episode_id,
        detection_status="risks_detected" if risk_flags else "no_risks_detected",
        risk_count=risk_count,
        max_severity=max_severity(risk_flags),
        risk_flags=risk_flags,
        detector_version=DETECTOR_VERSION,
        source_trace_package=source_trace_package,
        ready_for_investigation=risk_count > 0,
        summary=build_detection_summary(episode_id, risk_flags),
    )


def resolve_detection_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    base_dir = Path(storage_dir) if storage_dir else DEFAULT_DETECTIONS_DIR
    return base_dir / f"{episode_id}_risks.json"


def save_detection_result(
    detection_result: RiskDetectionResult,
    storage_dir: str | Path | None = None,
) -> Path:
    output_path = resolve_detection_path(detection_result.episode_id, storage_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(detection_result.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return output_path


def load_detection_result(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> RiskDetectionResult:
    input_path = resolve_detection_path(episode_id, storage_dir)
    if not input_path.exists():
        raise DetectionStorageError(f"Risk detection result not found: {input_path}")
    return RiskDetectionResult.model_validate_json(input_path.read_text(encoding="utf-8"))

