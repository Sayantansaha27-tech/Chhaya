"""Build the ProcurementOps ADK agent (Gemini + MCP toolset)."""

from __future__ import annotations

from typing import Any

from business_systems.procurementops.agent.config import AGENT_NAME, agent_model
from business_systems.procurementops.agent.persona import AGENT_DESCRIPTION, build_instruction


def build_procurement_agent(
    *,
    tools: list[Any] | None = None,
    model: str | None = None,
):
    """Return an ADK ``LlmAgent`` wired to the governed ProcurementOps MCP tools.

    ADK and the MCP toolset are imported lazily so this module stays cheap to
    import and unit tests can inject their own ``tools``.
    """
    from google.adk.agents import LlmAgent

    if tools is None:
        from business_systems.procurementops.mcp.adk_connector import build_procurementops_toolset

        tools = [build_procurementops_toolset()]

    return LlmAgent(
        name=AGENT_NAME,
        model=model or agent_model(),
        description=AGENT_DESCRIPTION,
        instruction=build_instruction(),
        tools=tools,
    )
