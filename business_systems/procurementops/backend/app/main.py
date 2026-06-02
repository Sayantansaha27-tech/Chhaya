"""Standalone ProcurementOps FastAPI application."""

from __future__ import annotations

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
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
