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
class ToolResult:
    """Outcome of a tool call, summarised for traces and the Agent Console.

    ``ok`` is False when the governed API refused the call (the MCP client
    returns ``{"ok": False, "status": ..., "error": ...}`` for 4xx instead of
    raising). ``blocked`` marks governance refusals so a UI can show "BLOCKED"
    distinctly from validation errors. Two shapes count as blocked: an HTTP 403
    (auth-role / local control gate), and a 200 whose payload carries the
    governance verdict as data (``can_execute: false`` / a ``*_blocked``
    final outcome) — the governed attempt routes report blocks that way so the
    agent can read and remediate them.
    """

    name: str
    ok: bool
    blocked: bool = False
    status: int | None = None
    error: Any = None
    summary: str = ""


@dataclass
class AgentRunResult:
    task: str
    final_text: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    tool_results: list[ToolResult] = field(default_factory=list)
    # Ordered, JSON-ready event stream for UIs:
    #   {"type": "tool_call", "name", "args"}
    #   {"type": "tool_result", "name", "ok", "blocked", "status", "error", "summary"}
    #   {"type": "final_text", "text"}
    trace: list[dict[str, Any]] = field(default_factory=list)
    event_count: int = 0

    @property
    def blocked_count(self) -> int:
        return sum(1 for entry in self.trace if entry.get("type") == "tool_result" and entry.get("blocked"))

    def format(self) -> str:
        lines = [f"TASK: {self.task}", ""]
        if self.tool_calls:
            lines.append("TOOL CALLS:")
            results_by_call: list[str] = []
            for entry in self.trace:
                if entry.get("type") == "tool_result":
                    if entry.get("blocked"):
                        results_by_call.append("BLOCKED")
                    elif entry.get("ok"):
                        results_by_call.append("ok")
                    else:
                        results_by_call.append(f"error {entry.get('status') or ''}".strip())
            for i, call in enumerate(self.tool_calls, 1):
                outcome = f"  -> {results_by_call[i - 1]}" if i <= len(results_by_call) else ""
                lines.append(f"  {i}. {call.name}({_fmt_args(call.args)}){outcome}")
            lines.append("")
        lines.append("AGENT:")
        lines.append(self.final_text or "(no final text)")
        return "\n".join(lines)


def _fmt_args(args: dict[str, Any]) -> str:
    return ", ".join(f"{k}={v!r}" for k, v in (args or {}).items())


def _summarise(value: Any, limit: int = 400) -> str:
    text = repr(value)
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _unwrap_mcp_payload(response: Any) -> Any:
    """Unwrap ADK's MCP envelope down to the tool's actual return value.

    ADK returns the MCP ``CallToolResult`` model dump:
    ``{"content": [{"type": "text", "text": "<json>"}], "structuredContent": {...}, "isError": ...}``.
    FastMCP puts dict returns in ``structuredContent`` (wrapping non-dict
    returns as ``{"result": ...}``); older paths only carry JSON text content.
    """
    payload = response
    if isinstance(payload, dict) and ("content" in payload or "structuredContent" in payload):
        structured = payload.get("structuredContent")
        if structured is not None:
            payload = structured
        else:
            texts = [
                item.get("text")
                for item in payload.get("content") or []
                if isinstance(item, dict) and item.get("type") == "text" and item.get("text")
            ]
            if texts:
                try:
                    import json

                    payload = json.loads(texts[0])
                except ValueError:
                    payload = texts[0]
    if isinstance(payload, dict) and set(payload.keys()) == {"result"}:
        payload = payload["result"]
    return payload


def _classify_response(name: str, response: Any) -> ToolResult:
    """Map a raw MCP tool response onto a ToolResult.

    The MCP proxy returns ``{"ok": False, "status": <4xx>, "error": ...}`` for
    refused calls. Governed attempt routes additionally report blocks as data in
    a 200 payload (``can_execute: false`` / ``final_outcome: "governed_blocked"``)
    so the agent can remediate — surface those as blocked too.
    """
    payload = _unwrap_mcp_payload(response)
    if isinstance(payload, dict) and payload.get("ok") is False:
        status = payload.get("status")
        return ToolResult(
            name=name,
            ok=False,
            blocked=status == 403,
            status=status if isinstance(status, int) else None,
            error=payload.get("error"),
            summary=_summarise(payload),
        )
    if isinstance(payload, dict):
        outcome = payload.get("final_outcome")
        governance_blocked = payload.get("can_execute") is False or (
            isinstance(outcome, str) and "blocked" in outcome
        )
        if governance_blocked:
            return ToolResult(
                name=name,
                ok=False,
                blocked=True,
                status=None,
                error=payload.get("reason") or outcome or "governance blocked",
                summary=_summarise(payload),
            )
    return ToolResult(name=name, ok=True, summary=_summarise(payload))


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
                tool_call = ToolCall(name=call.name, args=dict(call.args or {}))
                result.tool_calls.append(tool_call)
                result.trace.append({"type": "tool_call", "name": tool_call.name, "args": tool_call.args})
            for response in event.get_function_responses() or []:
                tool_result = _classify_response(response.name, response.response)
                result.tool_results.append(tool_result)
                result.trace.append(
                    {
                        "type": "tool_result",
                        "name": tool_result.name,
                        "ok": tool_result.ok,
                        "blocked": tool_result.blocked,
                        "status": tool_result.status,
                        "error": tool_result.error,
                        "summary": tool_result.summary,
                    }
                )
            if event.is_final_response() and event.content and event.content.parts:
                text = "".join(part.text for part in event.content.parts if getattr(part, "text", None))
                if text:
                    result.final_text = text
    finally:
        await runner.close()

    if result.final_text:
        result.trace.append({"type": "final_text", "text": result.final_text})
    return result
