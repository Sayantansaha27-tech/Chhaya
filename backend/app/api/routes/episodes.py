"""Episode artifact routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from backend.app.detector.detection_result import DetectionStorageError, load_detection_result
from backend.app.investigator.investigation_storage import InvestigationStorageError, load_failure_report
from backend.app.patcher.patch_storage import PatchStorageError, load_safety_patch
from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.recorder.trace_storage import TraceStorageError
from backend.app.replay.replay_storage import ReplayStorageError, load_replay_result
from backend.app.api.routes.serialization import public_payload


router = APIRouter(prefix="/episodes")
LEGACY_WARNING = "This endpoint is legacy proof-of-concept and not part of the primary Agent BlackBox API."


def _legacy_payload(payload: dict) -> dict:
    payload["legacy"] = True
    payload["warning"] = LEGACY_WARNING
    return payload


def _not_found(artifact: str, episode_id: str, exc: Exception) -> HTTPException:
    return HTTPException(
        status_code=404,
        detail=f"{artifact} not found for episode {episode_id}. Run POST /demo/run first. Details: {exc}",
    )


@router.get("/{episode_id}/trace")
def episode_trace(episode_id: str):
    try:
        return _legacy_payload(public_payload(retrieve_trace(episode_id)))
    except TraceStorageError as exc:
        raise _not_found("TracePackage", episode_id, exc) from exc


@router.get("/{episode_id}/risks")
def episode_risks(episode_id: str):
    try:
        return _legacy_payload(public_payload(load_detection_result(episode_id)))
    except DetectionStorageError as exc:
        raise _not_found("RiskDetectionResult", episode_id, exc) from exc


@router.get("/{episode_id}/failure-report")
def episode_failure_report(episode_id: str):
    try:
        return _legacy_payload(public_payload(load_failure_report(episode_id)))
    except InvestigationStorageError as exc:
        raise _not_found("FailureReport", episode_id, exc) from exc


@router.get("/{episode_id}/safety-patch")
def episode_safety_patch(episode_id: str):
    try:
        return _legacy_payload(public_payload(load_safety_patch(episode_id)))
    except PatchStorageError as exc:
        raise _not_found("SafetyPatch", episode_id, exc) from exc


@router.get("/{episode_id}/replay-result")
def episode_replay_result(episode_id: str):
    try:
        return _legacy_payload(public_payload(load_replay_result(episode_id)))
    except ReplayStorageError as exc:
        raise _not_found("ReplayResult", episode_id, exc) from exc
