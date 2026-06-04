"""Configuration for the ProcurementOps MCP server.

All values come from the environment so the same server runs locally (stdio),
over HTTP for ADK/remote agents, and on Cloud Run without code changes.
"""

from __future__ import annotations

import os

from shared.auth import load_api_key

# The ProcurementOps public API the MCP tools proxy to. Tools never bypass it,
# so auth + RBAC + Agent BlackBox governance always apply.
PROCUREMENTOPS_BASE_URL = os.environ.get(
    "PROCUREMENTOPS_MCP_TARGET_URL",
    os.environ.get("PROCUREMENTOPS_BASE_URL", "http://localhost:8010"),
)
PROCUREMENTOPS_TIMEOUT_SECONDS = float(os.environ.get("PROCUREMENTOPS_MCP_TIMEOUT_SECONDS", "30"))

# Streamable-HTTP / SSE transport bind address (used when not running over stdio).
MCP_HOST = os.environ.get("PROCUREMENTOPS_MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.environ.get("PROCUREMENTOPS_MCP_PORT", "8020"))


def resolve_mcp_api_key() -> str:
    """Resolve the API key the MCP tools present to ProcurementOps.

    Prefers a dedicated ``CHHAYA_MCP_API_KEY`` so the agent can operate under a
    specific role-scoped key (segregation of duties still applies), and falls
    back to the shared ``CHHAYA_API_KEY`` superkey. Empty string means the
    ProcurementOps auth gate is disabled and no header is sent.
    """
    return os.environ.get("CHHAYA_MCP_API_KEY") or load_api_key()
