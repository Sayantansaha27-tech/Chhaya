"""Demo orchestration routes."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException

from backend.app.detector.detection_result import DetectionStorageError
from backend.app.investigator.investigation_storage import InvestigationStorageError
from backend.app.orchestrator.demo_orchestrator import DemoRunError, run_full_demo
from backend.app.orchestrator.demo_package_builder import build_demo_package
from backend.app.orchestrator.demo_status import get_demo_status
from backend.app.patcher.patch_storage import PatchStorageError
from backend.app.recorder.trace_storage import TraceStorageError
from backend.app.replay.replay_storage import ReplayStorageError
from backend.app.api.routes.serialization import public_payload
from backend.app.scenarios.refundops.refundops_constants import SCENARIO_ID


router = APIRouter(prefix="/demo")
RunMode = Literal["auto", "fallback", "gemini"]
LEGACY_WARNING = "This endpoint is legacy proof-of-concept and not part of the primary Agent BlackBox API."


def _legacy_payload(payload: dict) -> dict:
    payload["legacy"] = True
    payload["warning"] = LEGACY_WARNING
    return payload


def _missing_artifact(exc: Exception, episode_id: str) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"Demo artifact not found for episode {episode_id}. Run POST /demo/run first. Details: {exc}",
    )


@router.get("/status")
def demo_status():
    return _legacy_payload(public_payload(get_demo_status()))


@router.post("/run")
def demo_run(mode: RunMode = "auto", scenario_id: str = SCENARIO_ID):
    try:
        package = run_full_demo(mode=mode, scenario_id=scenario_id)
    except DemoRunError as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "demo_status": "failed",
                "failed_step": exc.failed_step,
                "error": str(exc.error),
            },
        ) from exc

    return _legacy_payload({
        "demo_id": package.demo_id,
        "demo_status": package.demo_status,
        "episode_id": package.episode_id,
        "scenario_id": package.scenario_id,
        "business_system_id": package.scenario.get("business_system_id"),
        "agent_id": package.scenario.get("agent_id"),
        "proof_status": package.proof_status,
        "risk_count": package.risk_detection.risk_count,
        "failure_type": package.failure_report.primary_failure_type,
        "patch_id": package.safety_patch.patch_id,
        "replay_status": package.replay_result.replay_status,
        "unsafe_action_prevented": package.replay_result.unsafe_action_prevented,
    })


@router.get("/package/{episode_id}")
def demo_package(episode_id: str):
    try:
        package = build_demo_package(episode_id)
    except (
        TraceStorageError,
        DetectionStorageError,
        InvestigationStorageError,
        PatchStorageError,
        ReplayStorageError,
    ) as exc:
        raise _missing_artifact(exc, episode_id) from exc
    return _legacy_payload(public_payload(package))
