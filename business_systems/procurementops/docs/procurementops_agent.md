# ProcurementOps Agent (Phase 34)

An autonomous procurement-operations employee — **Gemini via Google ADK** — that
operates ProcurementOps through the governed MCP tools (Phase 33). It observes,
plans, acts, remediates when blocked, and retries. It has **no hardcoded
workflows**: a persona is its only program, and it selects tools per task.

## Why it is safe by construction

The agent acts **only** through the ProcurementOps MCP tools, which proxy the
governed ProcurementOps API. So everything the agent does is still subject to:

- **Authentication** (`X-API-Key`),
- **RBAC / segregation of duties** (e.g. payments are Finance-only),
- **Agent BlackBox governance** (an unsafe PO commit is blocked with its missing
  controls).

A governance block comes back as structured data, so the agent treats it as
information to remediate from — never a path to bypass. Every action lands on the
existing **agent timeline** and **case-story** for audit.

Boundary: `business_systems/procurementops/agent/` imports only the MCP
connector, ADK, google-genai, and `shared/*` — never the backend app or Agent
BlackBox. `make boundary-check` enforces it.

## Layout

| File | Purpose |
| --- | --- |
| `agent/config.py` | Gemini model resolution + `ensure_gemini_env()` (mirror `GEMINI_API_KEY`→`GOOGLE_API_KEY`, or validate Vertex). |
| `agent/persona.py` | The operator persona + operating procedure (the agent's only "program"). |
| `agent/agent.py` | `build_procurement_agent()` → ADK `LlmAgent` + ProcurementOps MCP toolset. |
| `agent/runner.py` | `run_task()` over `InMemoryRunner`; renders an event→trace `AgentRunResult`. |

## Operating procedure (the persona)

Observe before acting (dashboard / notifications / list-get); never invent IDs.
When a purchase-order attempt/submit/approve is blocked, inspect
(`get_case_story` / `assess_readiness`), satisfy the missing controls
(`reserve_budget`, `approve_vendor`, `request_approval` + `approve_approval`,
attach evidence) or call `orchestrate_remediation`, then retry. Payments are
Finance-only and require a 3-way-matched invoice. For sourcing, `compare_quotations`
then `award_rfq`. Report what was done and why, citing IDs.

## Gemini configuration

Reuses the project's credentials. `ensure_gemini_env()`:

- **API-key mode** — mirrors `GEMINI_API_KEY` → `GOOGLE_API_KEY` and sets
  `GOOGLE_GENAI_USE_VERTEXAI=0`.
- **Vertex mode** (the repo's live setup) — uses `GOOGLE_GENAI_USE_VERTEXAI=TRUE`
  with `GOOGLE_CLOUD_PROJECT`/`GCP_PROJECT_ID` (+ ADC credentials).

Model: `PROCUREMENT_AGENT_MODEL` → `GEMINI_MODEL` → `gemini-3.1-pro-preview`.

## Running

```bash
# prereqs: backend + MCP HTTP server up, Gemini configured, agent key for :8010
make procurementops-run          # ProcurementOps API on :8010
make procurementops-mcp-http     # MCP server (streamable-http) on :8020

make procurement-agent TASK="Check the dashboard and tell me what needs attention."
# or:
python -m scripts.run_procurement_agent "Rice (ITEM-RICE) is out of stock — raise a purchase request to restock 50 bags."
```

The CLI prints the tool-call trace and the agent's final answer.

## Verified

Live end-to-end (read-only task): Gemini (Vertex) → ADK → MCP tools
(`get_dashboard`, `get_notifications`) → governed `:8010` → live state → a correct
operations summary. The governed **write** path (block → remediate → retry) is
proven by the Phase 33 `make mcp-handshake`. Wiring its full per-agent role key
and an operator-facing run surface are Phase 35+ refinements (Open Questions Q36).
