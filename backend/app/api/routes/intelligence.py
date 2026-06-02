"""Read-only Gemini intelligence API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.app.api.routes.serialization import public_payload
from backend.app.intelligence.gemini_config import load_gemini_config
from backend.app.intelligence.intelligence_models import (
    IntelligenceArtifactListResponse,
    IntelligenceCaseRequest,
)
from backend.app.intelligence.intelligence_service import IntelligenceService
from shared.mongodb.config import load_mongodb_config


router = APIRouter(prefix="/intelligence")


@router.get("/health")
def intelligence_health():
    gemini_config = load_gemini_config()
    mongodb_config = load_mongodb_config()
    return public_payload(
        {
            "status": "ok",
            "gemini_configured": gemini_config.configured,
            "mongodb_enabled": mongodb_config.enabled,
            "model": gemini_config.model,
            "provider": gemini_config.provider,
            "live_ready": bool(gemini_config.configured and mongodb_config.ready),
        }
    )


@router.post("/explain-case")
def explain_case(request: IntelligenceCaseRequest):
    return public_payload(IntelligenceService().generate_case_explanation(request))


@router.post("/similar-cases")
def similar_cases(request: IntelligenceCaseRequest):
    return public_payload(IntelligenceService().retrieve_similar_cases(request))


@router.post("/summarize-governance-case")
def summarize_governance_case(request: IntelligenceCaseRequest):
    return public_payload(IntelligenceService().summarize_governance_case(request))


@router.post("/compare-remediation")
def compare_remediation(request: IntelligenceCaseRequest):
    return public_payload(IntelligenceService().compare_remediation(request))


@router.get("/artifacts/latest")
def latest_artifact(
    business_system_id: str | None = Query(default=None),
    object_id: str | None = Query(default=None),
    artifact_type: str | None = Query(default=None),
):
    artifact = IntelligenceService().get_latest_artifact(
        business_system_id=business_system_id,
        object_id=object_id,
        artifact_type=artifact_type,
    )
    if artifact is None:
        raise HTTPException(status_code=404, detail="No intelligence artifact found.")
    return public_payload(artifact)


@router.get("/artifacts/{artifact_id}")
def artifact_by_id(artifact_id: str):
    artifact = IntelligenceService().get_artifact(artifact_id)
    if artifact is None:
        raise HTTPException(status_code=404, detail=f"Intelligence artifact {artifact_id} not found.")
    return public_payload(artifact)


@router.get("/artifacts")
def list_artifacts(
    business_system_id: str | None = Query(default=None),
    object_id: str | None = Query(default=None),
    artifact_type: str | None = Query(default=None),
):
    artifacts = IntelligenceService().list_artifacts(
        business_system_id=business_system_id,
        object_id=object_id,
        artifact_type=artifact_type,
    )
    return public_payload(IntelligenceArtifactListResponse(count=len(artifacts), items=artifacts))

