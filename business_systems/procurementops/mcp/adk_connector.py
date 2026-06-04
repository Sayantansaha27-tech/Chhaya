"""Google ADK connector for the ProcurementOps MCP server.

Returns an ADK ``MCPToolset`` pointed at the running streamable-HTTP MCP server,
ready to attach to a Gemini agent in Phase 34. ADK is imported lazily so the MCP
server itself never depends on it and importing this module stays cheap.

The agent's API key is sent as an ``X-API-Key`` header on the MCP transport, so
the ProcurementOps auth + RBAC still apply to every tool call the agent makes.
"""

from __future__ import annotations

from typing import Any

from business_systems.procurementops.mcp.config import MCP_HOST, MCP_PORT, resolve_mcp_api_key


def streamable_http_url() -> str:
    """Default URL of the MCP server's streamable-HTTP endpoint (FastMCP serves `/mcp`)."""
    return f"http://{MCP_HOST}:{MCP_PORT}/mcp"


def build_connection_params(url: str | None = None, api_key: str | None = None) -> Any:
    """Build ADK ``StreamableHTTPConnectionParams`` with the agent's auth header.

    Factored out so the URL + header wiring is testable without constructing a
    toolset or reaching the network.
    """
    from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

    resolved_url = url or streamable_http_url()
    key = api_key if api_key is not None else resolve_mcp_api_key()
    headers = {"X-API-Key": key} if key else None
    return StreamableHTTPConnectionParams(url=resolved_url, headers=headers)


def build_procurementops_toolset(
    url: str | None = None,
    api_key: str | None = None,
    tool_filter: list[str] | None = None,
) -> Any:
    """Return an ADK ``MCPToolset`` for the ProcurementOps MCP server.

    Attach the result to a Gemini ``LlmAgent`` (Phase 34). ADK connects lazily
    when the agent first lists/calls tools, so the HTTP server must be running by
    then (``make procurementops-mcp-http``).
    """
    from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset

    return MCPToolset(
        connection_params=build_connection_params(url=url, api_key=api_key),
        tool_filter=tool_filter,
    )
