"""Core Agent BlackBox runtime routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from backend.app.api.routes.serialization import public_payload
from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage
from backend.app.blackbox_core.evidence_summary import AuditHealth, build_evidence_summary
from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.blackbox_core.storage import (
    CoreStorageError,
    list_core_governance_packages,
    load_core_governance_package,
    load_latest_core_governance_package,
)
from shared.mongodb.config import load_mongodb_config
from shared.mongodb.health import mongodb_status


router = APIRouter(prefix="/core")


def _package_url(episode_id: str) -> str:
    return f"/core/governance-packages/{episode_id}"


def _evidence_summary_url(episode_id: str) -> str:
    return f"/core/episodes/{episode_id}/evidence-summary"


def _package_payload(package: CoreGovernancePackage) -> dict:
    payload = package.model_dump(mode="json")
    payload["episode_id"] = package.episode.episode_id
    payload["package_url"] = _package_url(package.episode.episode_id)
    payload["evidence_summary_url"] = _evidence_summary_url(package.episode.episode_id)
    return payload


def _load_package_or_404(episode_id: str) -> CoreGovernancePackage:
    try:
        return load_core_governance_package(episode_id)
    except CoreStorageError as exc:
        raise HTTPException(
            status_code=404,
            detail=f"Core governance package not found for episode {episode_id}.",
        ) from exc


@router.get("/health")
def core_health():
    registry_status = load_default_registries().status()
    return {
        "status": "ok",
        "service": "agent-blackbox-core",
        "core_runtime": "available",
        "registries": registry_status.model_dump(mode="json"),
        "demo_runtime_required": False,
    }


@router.get("/mongodb/status")
def core_mongodb_status(full: bool = Query(False)):
    config = load_mongodb_config()
    return public_payload(
        mongodb_status(
            owner="agent_blackbox",
            storage_mode=config.agent_blackbox_storage_mode,
            config=config,
            full=full,
        )
    )


@router.post("/smoke-run")
def core_smoke_run():
    package = run_core_governance_smoke(save=True)
    decision = package.governance_decision
    episode_id = package.episode.episode_id
    return public_payload(
        {
            "schema_version": package.schema_version,
            "episode_id": episode_id,
            "package_id": package.package_id,
            "package_url": _package_url(episode_id),
            "evidence_summary_url": _evidence_summary_url(episode_id),
            "tool_attempt_id": package.tool_attempts[0].tool_attempt_id,
            "governance_status": package.governance_status,
            "governance_decision": decision.decision if decision else None,
            "missing_controls": decision.missing_controls if decision else [],
            "risk_count": len(package.risk_signals),
            "failure_finding_count": len(package.failure_findings),
            "safety_control_count": len(package.safety_controls),
            "replay_verification_status": package.replay_verification_request.verification_status,
        }
    )


@router.get("/registries/status")
def core_registry_status():
    return public_payload(load_default_registries().status())


@router.get("/governance-packages/latest")
def latest_governance_package():
    try:
        package = load_latest_core_governance_package()
    except CoreStorageError as exc:
        raise HTTPException(
            status_code=404,
            detail="No core governance package found. Run POST /core/smoke-run first.",
        ) from exc
    return public_payload(_package_payload(package))


@router.get("/governance-packages/{episode_id}")
def governance_package_by_episode(episode_id: str):
    return public_payload(_package_payload(_load_package_or_404(episode_id)))


@router.get("/episodes/{episode_id}/decision")
def episode_decision(episode_id: str):
    package = _load_package_or_404(episode_id)
    decision = package.governance_decision
    if decision is None:
        raise HTTPException(status_code=404, detail=f"Governance decision not found for episode {episode_id}.")
    return public_payload(
        {
            "episode_id": episode_id,
            "schema_version": decision.schema_version,
            "tool_attempt_id": decision.tool_attempt_id,
            "decision": decision.decision,
            "missing_controls": decision.missing_controls,
            "satisfied_controls": decision.satisfied_controls,
            "decision_reason": decision.decision_reason,
            "can_execute": decision.decision in {"allow", "allow_with_warning"},
        }
    )


@router.get("/episodes/{episode_id}/risks")
def episode_risks(episode_id: str):
    package = _load_package_or_404(episode_id)
    return public_payload(
        {
            "episode_id": episode_id,
            "risk_count": len(package.risk_signals),
            "risk_signals": package.risk_signals,
        }
    )


@router.get("/episodes/{episode_id}/controls")
def episode_controls(episode_id: str):
    package = _load_package_or_404(episode_id)
    return public_payload(
        {
            "episode_id": episode_id,
            "control_count": len(package.safety_controls),
            "safety_controls": package.safety_controls,
        }
    )


@router.get("/episodes/{episode_id}/evidence-summary")
def episode_evidence_summary(episode_id: str):
    return public_payload(build_evidence_summary(_load_package_or_404(episode_id)))


@router.get("/audit-health")
def audit_health():
    packages = list_core_governance_packages()
    latest = packages[0] if packages else None
    storage_mode = load_mongodb_config().agent_blackbox_storage_mode
    return public_payload(
        AuditHealth(
            status="ok",
            storage_mode=storage_mode,
            latest_package_available=latest is not None,
            latest_episode_id=latest.episode.episode_id if latest else None,
            package_count=len(packages),
        )
    )
