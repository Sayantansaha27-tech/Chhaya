"""FastAPI app entrypoint for Agent BlackBox."""

from __future__ import annotations

import os
import sys
from pathlib import Path

if __package__ and __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shared.auth import ApiKeyAuthMiddleware

from backend.app.api.routes.core import router as core_router
from backend.app.api.routes.demo import router as demo_router
from backend.app.api.routes.episodes import router as episodes_router
from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.intelligence import router as intelligence_router
from backend.app.api.routes.integrations import router as integrations_router


app = FastAPI(title="Agent BlackBox API", version="0.1.0")
# Auth is added before CORS so CORS stays the outermost middleware — a 401 from the
# auth gate still carries CORS headers, so the browser surfaces the real error.
app.add_middleware(ApiKeyAuthMiddleware, exempt_paths=frozenset({"/core/health"}))
# CORS_ALLOW_ORIGINS extends (never replaces) the local dev origins, so the deployed
# console origin can be granted via env without code changes.
_extra_origins = [
    origin.strip()
    for origin in os.environ.get("CORS_ALLOW_ORIGINS", "").split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", *_extra_origins],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router)
app.include_router(core_router)
app.include_router(integrations_router)
app.include_router(demo_router)
app.include_router(episodes_router)
app.include_router(intelligence_router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": "agent-blackbox-backend",
        "status": "ok",
        "docs": "/docs",
    }
