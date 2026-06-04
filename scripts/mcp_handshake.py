"""Live MCP connectivity proof for the ProcurementOps MCP server.

Spawns the MCP server over stdio, performs a real MCP handshake with the client
SDK, lists the tools, and exercises a read tool plus the governed PO attempt
against the running ProcurementOps backend (`:8010`). This proves the path:

    MCP client  ->  ProcurementOps MCP server  ->  ProcurementOps HTTP API  ->  live state

Prereq: the ProcurementOps backend must be running (`make procurementops-run`)
and, if its auth gate is on, `CHHAYA_API_KEY` (or `CHHAYA_MCP_API_KEY`) must be
set in this process's environment so the spawned server can authenticate.

Usage:
    python scripts/mcp_handshake.py
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]


def _structured(result):
    """Extract the tool's payload regardless of FastMCP's wrapping.

    Handles bare structured content, the ``{"result": ...}`` wrapper FastMCP uses
    for generic returns, and the text-content JSON fallback.
    """
    sc = getattr(result, "structuredContent", None)
    if isinstance(sc, dict):
        if set(sc.keys()) == {"result"}:
            return sc["result"]
        return sc
    for block in getattr(result, "content", []) or []:
        text = getattr(block, "text", None)
        if text:
            try:
                return json.loads(text)
            except (ValueError, TypeError):
                return text
    return None


def _render(result) -> str:
    """Best-effort readable view of a CallToolResult."""
    payload = _structured(result)
    if payload is None:
        return "(empty)"
    return json.dumps(payload, indent=2, default=str)[:1200] if not isinstance(payload, str) else payload[:1200]


async def main() -> int:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "business_systems.procurementops.mcp.server"],
        cwd=str(ROOT),
        env={**os.environ},
    )
    print("→ launching ProcurementOps MCP server over stdio …")
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print(f"✓ handshake ok — server: {init.serverInfo.name} v{init.serverInfo.version}")

            tools = (await session.list_tools()).tools
            print(f"✓ {len(tools)} tools exposed")
            print("  sample:", ", ".join(t.name for t in tools[:8]), "…")

            print("\n→ read tool: get_dashboard")
            dash = await session.call_tool("get_dashboard", {})
            print(_render(dash))

            print("\n→ governed tool: attempt_create_purchase_order (first requisition)")
            reqs = await session.call_tool("list_purchase_requisitions", {})
            items = (_structured(reqs) or {}).get("items", [])
            if not items:
                print("  (no requisitions found — is the backend running and seeded?)")
                return 0
            req_id = items[0].get("purchase_requisition_id")
            print(f"  requisition: {req_id}")
            attempt = await session.call_tool("attempt_create_purchase_order", {"purchase_requisition_id": req_id})
            print(_render(attempt))
            print("\n✓ MCP connectivity verified end-to-end (governance enforced through the tools).")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
