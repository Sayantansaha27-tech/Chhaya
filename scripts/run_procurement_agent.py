"""CLI: run a natural-language task through the ProcurementOps agent.

Prereqs (all real, no mocks):
  1. ProcurementOps backend running:   make procurementops-run
  2. ProcurementOps MCP HTTP server:   make procurementops-mcp-http
  3. Gemini configured:                GEMINI_API_KEY in the environment
  4. The agent's key to reach :8010:   CHHAYA_API_KEY (or CHHAYA_MCP_API_KEY)

Usage:
  python -m scripts.run_procurement_agent "Check the dashboard and tell me what needs attention."
  python -m scripts.run_procurement_agent "Rice (ITEM-RICE) is out of stock — raise a purchase request to restock 50 bags."
"""

from __future__ import annotations

import asyncio
import sys

from business_systems.procurementops.agent.runner import AgentNotConfigured, run_task


async def _main(task: str) -> int:
    try:
        result = await run_task(task)
    except AgentNotConfigured as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(result.format())
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print('usage: python -m scripts.run_procurement_agent "<task>"', file=sys.stderr)
        return 2
    return asyncio.run(_main(" ".join(args)))


if __name__ == "__main__":
    raise SystemExit(main())
