"""Gemini + Google ADK procurement operations agent (Phase 34).

An autonomous procurement-operations employee that operates ProcurementOps
*through the governed MCP tools* (Phase 33) — observe, plan, act, and
remediate-on-block, then retry. It has no hardcoded workflows: it chooses tools
from their descriptions to accomplish whatever task it is given.

Because it acts only through the MCP tools (which proxy the governed
ProcurementOps API), authentication, RBAC / segregation of duties, and Agent
BlackBox governance all still apply to everything the agent does, and every
action is recorded on the existing agent timeline / case-story.

Boundary: this package imports only the ProcurementOps MCP connector, ADK,
google-genai, and `shared/*`. It does not import the ProcurementOps backend app
or Agent BlackBox.
"""
