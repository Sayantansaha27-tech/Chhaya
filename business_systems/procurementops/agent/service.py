"""HTTP service for the ProcurementOps Gemini agent (the Agent Console backend).

A thin FastAPI shell around :func:`runner.run_task` so the deployed console can
give the agent tasks. The agent itself still acts ONLY through the governed MCP
tools — this service adds no privileged path; it just exposes "run a task" and
returns the trace (tool calls, governed outcomes, final answer).

Auth follows the project pattern: every POST requires the shared API key when
one is configured (`shared.auth.ApiKeyAuthMiddleware`); health is open. CORS
mirrors the other apps (`CORS_ALLOW_ORIGINS` extends the localhost origins).

Single-container deployment: set ``AGENT_SPAWN_MCP=true`` to have this service
spawn the MCP server subprocess on startup (Cloud Run runs one container; the
MCP server listens on localhost and proxies to ``PROCUREMENTOPS_BASE_URL``).
"""

from __future__ import annotations

import asyncio
import contextlib
import os
import subprocess
import sys
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from shared.auth import ApiKeyAuthMiddleware

from business_systems.procurementops.agent.config import agent_model, ensure_gemini_env
from business_systems.procurementops.agent.runner import AgentNotConfigured, run_task
from business_systems.procurementops.mcp.config import PROCUREMENTOPS_BASE_URL
from business_systems.procurementops.mcp.adk_connector import streamable_http_url

RUN_TIMEOUT_SECONDS = float(os.environ.get("AGENT_RUN_TIMEOUT_SECONDS", "240"))

_mcp_process: subprocess.Popen | None = None


def _spawn_mcp_enabled() -> bool:
    return os.environ.get("AGENT_SPAWN_MCP", "").strip().lower() in {"1", "true", "yes", "on"}


@contextlib.asynccontextmanager
async def _lifespan(app: FastAPI):
    global _mcp_process
    if _spawn_mcp_enabled():
        _mcp_process = subprocess.Popen(
            [sys.executable, "-m", "business_systems.procurementops.mcp.server", "--http"],
        )
    try:
        yield
    finally:
        if _mcp_process is not None:
            _mcp_process.terminate()
            _mcp_process = None


app = FastAPI(
    title="ProcurementOps Agent Service",
    description="Gives tasks to the Gemini + ADK procurement agent, which acts through governed MCP tools.",
    version="0.1.0",
    lifespan=_lifespan,
)

app.add_middleware(ApiKeyAuthMiddleware, exempt_paths=frozenset({"/agent/health"}))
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


class AgentRunRequest(BaseModel):
    task: str = Field(min_length=3, max_length=2000)
    user_id: str = Field(default="operator", max_length=100)


@app.get("/agent/health")
def health() -> dict:
    return {
        "status": "ok",
        "service": "procurementops-agent",
        "gemini_configured": ensure_gemini_env(),
        "model": agent_model(),
        "mcp_url": streamable_http_url(),
        "procurementops_base_url": PROCUREMENTOPS_BASE_URL,
        "mcp_spawned": _mcp_process is not None and _mcp_process.poll() is None,
    }


@app.post("/agent/run")
async def run(request: AgentRunRequest) -> dict:
    started = time.monotonic()
    try:
        result = await asyncio.wait_for(
            run_task(request.task, user_id=request.user_id),
            timeout=RUN_TIMEOUT_SECONDS,
        )
    except AgentNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except asyncio.TimeoutError as exc:
        raise HTTPException(
            status_code=504,
            detail=f"Agent run exceeded {RUN_TIMEOUT_SECONDS:.0f}s. Try a smaller task.",
        ) from exc
    except Exception as exc:  # MCP/transport failures — surface, never fabricate a result
        raise HTTPException(status_code=502, detail=f"Agent run failed: {exc}") from exc

    return {
        "task": result.task,
        "final_text": result.final_text,
        "tool_calls": [{"name": c.name, "args": c.args} for c in result.tool_calls],
        "trace": result.trace,
        "event_count": result.event_count,
        "blocked_count": result.blocked_count,
        "duration_seconds": round(time.monotonic() - started, 2),
    }
