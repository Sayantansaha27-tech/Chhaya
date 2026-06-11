"""Standalone ProcurementOps FastAPI application."""

from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from shared.auth import ApiKeyAuthMiddleware

from business_systems.procurementops.backend.app.routes import router


app = FastAPI(
    title="ProcurementOps",
    description="Standalone procurement workflow system scaffold.",
    version="0.1.0",
)

# Gate state-changing requests behind the shared API key (added before CORS so CORS
# remains outermost). Then allow the governance console (Next.js dev server) to call in.
app.add_middleware(ApiKeyAuthMiddleware, exempt_paths=frozenset({"/procurementops/health"}))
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

app.include_router(router)
