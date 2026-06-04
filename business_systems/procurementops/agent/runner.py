"""Run a task through the ProcurementOps agent and collect a readable trace.

The agent acts through the governed MCP tools, so the MCP HTTP server
(`make procurementops-mcp-http`) and the ProcurementOps backend (`:8010`) must be
running, and Gemini must be configured (`GEMINI_API_KEY`).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any

from business_systems.procurementops.agent.agent import build_procurement_agent
from business_systems.procurementops.agent.config import APP_NAME, ensure_gemini_env


class AgentNotConfigured(RuntimeError):
    """Raised when Gemini is not configured for a live agent run."""


@dataclass
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass
class AgentRunResult:
    task: str
    final_text: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    event_count: int = 0

    def format(self) -> str:
        lines = [f"TASK: {self.task}", ""]
        if self.tool_calls:
            lines.append("TOOL CALLS:")
            for i, call in enumerate(self.tool_calls, 1):
                lines.append(f"  {i}. {call.name}({_fmt_args(call.args)})")
            lines.append("")
        lines.append("AGENT:")
        lines.append(self.final_text or "(no final text)")
        return "\n".join(lines)


def _fmt_args(args: dict[str, Any]) -> str:
    return ", ".join(f"{k}={v!r}" for k, v in (args or {}).items())


async def run_task(task: str, *, user_id: str = "operator", session_id: str | None = None) -> AgentRunResult:
    if not ensure_gemini_env():
        raise AgentNotConfigured(
            "Gemini is not configured. Set GEMINI_API_KEY (or GOOGLE_API_KEY), "
            "or configure Vertex via GOOGLE_GENAI_USE_VERTEXAI + GOOGLE_CLOUD_PROJECT."
        )

    from google.adk.runners import InMemoryRunner
    from google.genai import types

    agent = build_procurement_agent()
    runner = InMemoryRunner(agent=agent, app_name=APP_NAME)
    session_id = session_id or f"sess-{uuid.uuid4().hex[:8]}"

    result = AgentRunResult(task=task, final_text="")
    try:
        await runner.session_service.create_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
        message = types.Content(role="user", parts=[types.Part.from_text(text=task)])
        async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=message):
            result.event_count += 1
            for call in event.get_function_calls() or []:
                result.tool_calls.append(ToolCall(name=call.name, args=dict(call.args or {})))
            if event.is_final_response() and event.content and event.content.parts:
                text = "".join(part.text for part in event.content.parts if getattr(part, "text", None))
                if text:
                    result.final_text = text
    finally:
        await runner.close()

    return result
