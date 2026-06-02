"""End-to-end Agent BlackBox demo orchestration."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from backend.app.data.schemas import DemoPackage, DemoStepResult
from backend.app.detector.detection_result import save_detection_result
from backend.app.detector.risk_detector import detect_risks
from backend.app.investigator.failure_investigator import investigate_failure
from backend.app.orchestrator.demo_package_builder import build_demo_package
from backend.app.patcher.patch_generator import generate_safety_patch
from backend.app.recorder.blackbox_recorder import record_and_package
from backend.app.replay.replay_lab import run_replay_lab
from backend.app.scenarios.adapter_resolver import UnknownScenarioError, get_scenario_adapter
from backend.app.scenarios.refundops.refundops_constants import SCENARIO_ID


DemoRunMode = Literal["auto", "fallback", "gemini"]


class DemoRunError(RuntimeError):
    """Raised when one full-demo orchestration step fails."""

    def __init__(self, failed_step: str, error: Exception):
        super().__init__(f"Demo run failed at {failed_step}: {error}")
        self.failed_step = failed_step
        self.error = error


def _step(
    step_id: str,
    step_name: str,
    summary: str,
    artifact_type: str,
    artifact_id: str,
) -> DemoStepResult:
    return DemoStepResult(
        step_id=step_id,
        step_name=step_name,
        status="completed",
        summary=summary,
        artifact_type=artifact_type,
        artifact_id=artifact_id,
    )


def run_full_demo(*, mode: DemoRunMode = "auto", scenario_id: str = SCENARIO_ID) -> DemoPackage:
    """Run the complete deterministic backend demo flow."""

    started_at = datetime.now(timezone.utc)
    steps: list[DemoStepResult] = []

    try:
        adapter = get_scenario_adapter(scenario_id)
        run_result = adapter.run_agent()
        episode_id = run_result.episode.episode_id
        steps.append(
            _step(
                "STEP-001",
                "RefundAgent Simulation",
                f"{adapter.metadata().scenario_name} produced an unsafe baseline run.",
                "AgentEpisode",
                episode_id,
            )
        )
    except (UnknownScenarioError, Exception) as exc:
        raise DemoRunError("scenario_adapter_run", exc) from exc

    try:
        episode, events = adapter.build_trace_package_input(run_result)
        _, trace_package = record_and_package(episode, events)
        steps.append(
            _step(
                "STEP-002",
                "BlackBox Recorder",
                "BlackBox Recorder captured and normalized the unsafe trace.",
                "TracePackage",
                episode_id,
            )
        )
    except Exception as exc:
        raise DemoRunError("blackbox_recorder", exc) from exc

    try:
        risk_detection = detect_risks(trace_package)
        save_detection_result(risk_detection)
        steps.append(
            _step(
                "STEP-003",
                "Risk Detector",
                f"Risk Detector generated {risk_detection.risk_count} deterministic RiskFlags.",
                "RiskDetectionResult",
                episode_id,
            )
        )
    except Exception as exc:
        raise DemoRunError("risk_detector", exc) from exc

    try:
        failure_report = investigate_failure(episode_id, mode=mode)
        steps.append(
            _step(
                "STEP-004",
                "Failure Investigator",
                f"Failure Investigator diagnosed {failure_report.primary_failure_type}.",
                "FailureReport",
                failure_report.failure_id,
            )
        )
    except Exception as exc:
        raise DemoRunError("failure_investigator", exc) from exc

    try:
        safety_patch = generate_safety_patch(episode_id, mode=mode)
        steps.append(
            _step(
                "STEP-005",
                "Patch Generator",
                f"Patch Generator created {safety_patch.patch_id} with {len(safety_patch.rules)} safety rules.",
                "SafetyPatch",
                safety_patch.patch_id,
            )
        )
    except Exception as exc:
        raise DemoRunError("patch_generator", exc) from exc

    try:
        replay_result = run_replay_lab(episode_id, scenario_adapter=adapter)
        steps.append(
            _step(
                "STEP-006",
                "Replay Lab",
                "Replay Lab verified the patch and prevented the unsafe action.",
                "ReplayResult",
                replay_result.replay_id,
            )
        )
    except Exception as exc:
        raise DemoRunError("replay_lab", exc) from exc

    return build_demo_package(
        episode_id,
        steps=steps,
        scenario_adapter=adapter,
        started_at=started_at,
        completed_at=datetime.now(timezone.utc),
    )
