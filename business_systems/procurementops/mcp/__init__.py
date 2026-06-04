"""ProcurementOps MCP connectivity layer.

Exposes the governed ProcurementOps operations as Model Context Protocol (MCP)
tools so an external agent (Gemini + Google ADK, Phase 34) can operate the
procurement system. The server is a thin HTTP proxy over the ProcurementOps
public API (`:8010`): every tool calls a real route, so the existing
authentication, RBAC / segregation-of-duties, and Agent BlackBox governance all
still apply. There is no privileged path and no business logic here.

Boundary: this package imports only `shared/*`, `httpx`, and `mcp`. It does not
import the ProcurementOps backend app or Agent BlackBox.
"""
