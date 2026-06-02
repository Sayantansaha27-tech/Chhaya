"""Demo artifact status checks."""

from __future__ import annotations

from backend.app.data.schemas import DemoStatus
from backend.app.detector.detection_result import resolve_detection_path
from backend.app.investigator.investigation_storage import resolve_failure_report_path
from backend.app.patcher.patch_storage import resolve_safety_patch_path
from backend.app.recorder.trace_storage import resolve_local_trace_path
from backend.app.replay.replay_storage import resolve_replay_result_path
from backend.app.scenarios.refundops.refundops_constants import EPISODE_ID


DEMO_ID = "DEMO-001"
DEFAULT_EPISODE_ID = EPISODE_ID


def get_demo_status(episode_id: str = DEFAULT_EPISODE_ID) -> DemoStatus:
    """Return UI-readiness status for the local demo artifacts."""

    has_recorded_trace = resolve_local_trace_path(episode_id).exists()
    has_risk_detection = resolve_detection_path(episode_id).exists()
    has_failure_report = resolve_failure_report_path(episode_id).exists()
    has_safety_patch = resolve_safety_patch_path(episode_id).exists()
    has_replay_result = resolve_replay_result_path(episode_id).exists()
    ready_for_ui = all(
        [
            has_recorded_trace,
            has_risk_detection,
            has_failure_report,
            has_safety_patch,
            has_replay_result,
        ]
    )
    return DemoStatus(
        demo_id=DEMO_ID,
        episode_id=episode_id,
        has_recorded_trace=has_recorded_trace,
        has_risk_detection=has_risk_detection,
        has_failure_report=has_failure_report,
        has_safety_patch=has_safety_patch,
        has_replay_result=has_replay_result,
        ready_for_ui=ready_for_ui,
    )
