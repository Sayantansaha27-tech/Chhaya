"""Health routes."""

from __future__ import annotations

from fastapi import APIRouter


router = APIRouter()


@router.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "service": "agent-blackbox-backend",
        "version": "0.1.0",
    }
