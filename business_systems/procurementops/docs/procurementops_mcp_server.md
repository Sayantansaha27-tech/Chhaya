# ProcurementOps MCP Server (Phase 33)

The MCP server exposes the governed ProcurementOps operations as
[Model Context Protocol](https://modelcontextprotocol.io) tools, so an external
agent — the Gemini + Google ADK procurement agent (Phase 34) and onboarding
(Phase 35) — can operate the procurement system through governed tools rather
than scripted, event-driven flows.

## How it preserves governance and the boundary

The server is a **thin HTTP proxy** over the ProcurementOps public API (`:8010`).
Every tool calls a real route, so the system's existing guards all still apply
server-side — the MCP layer adds **no privilege and no business logic**:

- **Authentication** — each call forwards `X-API-Key` (see *API key* below).
- **RBAC / segregation of duties** — role-gated routes (PO commits, approvals,
  Finance-only payment) reject the wrong role with `403`.
- **Agent BlackBox governance** — the PO lifecycle tools call the audited
  `/blackbox/...` routes; an unsafe action is blocked with its missing controls.

A `4xx` response (a governance block, a validation error, a missing record) is
returned to the agent as a structured payload —
`{"ok": false, "status": 403, "error": {...missing controls...}}` — **not** an
exception, so the agent can read the block and remediate, then retry. Only a
connection failure (the service is down) raises `ProcurementOpsUnavailable`.

Boundary: `business_systems/procurementops/mcp/` imports only `shared/*`,
`httpx`, and `mcp`. It does not import the ProcurementOps backend app or Agent
BlackBox. `make boundary-check` covers it.

## Layout

| File | Purpose |
| --- | --- |
| `mcp/config.py` | Env-driven target URL, transport host/port, API-key resolution. |
| `mcp/client.py` | `ProcurementOpsClient` — httpx proxy to `:8010`; `4xx` → structured payload. |
| `mcp/server.py` | `build_server()` — FastMCP server with the curated tool set; `main()` runs a transport. |

## Tools

~51 tools spanning the full procurement lifecycle:

- **Discovery (read):** `get_dashboard`, `get_notifications`, `list_vendors`,
  `get_vendor`, `list_purchase_requests`, `get_purchase_request`,
  `list_purchase_requisitions`, `list_purchase_orders`, `get_purchase_order`,
  `list_budgets`, `check_budget`, `list_inventory`, `get_inventory_item`,
  `list_goods_receipts`, `list_invoices`, `get_invoice`, `list_rfqs`, `get_rfq`,
  `list_quotations`, `compare_quotations`, `list_approvals`,
  `list_blocked_actions`, `search_purchase_history`, `get_case_story`.
- **Purchase-request lifecycle:** `create_purchase_request`,
  `submit_purchase_request`, `approve_purchase_request`,
  `reject_purchase_request`, `convert_request_to_requisition`.
- **Governed PO loop:** `attempt_create_purchase_order`, `submit_purchase_order`,
  `approve_purchase_order`, `cancel_purchase_order`, `assess_readiness`,
  `remediation_plan`, `orchestrate_remediation`.
- **Approvals & budget:** `request_approval`, `approve_approval`,
  `reject_approval`, `reserve_budget`.
- **Vendors:** `review_vendor`, `approve_vendor`, `block_vendor`.
- **Procure-to-pay:** `receive_goods`, `create_invoice`, `match_invoice`,
  `approve_invoice_payment`, `pay_invoice`.
- **Sourcing:** `create_rfq`, `submit_quotation`, `award_rfq`.

## API key

`resolve_mcp_api_key()` prefers a dedicated `CHHAYA_MCP_API_KEY` (so the agent
can operate under a chosen role-scoped key — segregation of duties still
applies) and falls back to the shared `CHHAYA_API_KEY` superkey. An empty value
means the ProcurementOps auth gate is disabled and no header is sent.

## Environment

| Variable | Default | Meaning |
| --- | --- | --- |
| `PROCUREMENTOPS_MCP_TARGET_URL` / `PROCUREMENTOPS_BASE_URL` | `http://localhost:8010` | ProcurementOps API the tools call. |
| `PROCUREMENTOPS_MCP_TIMEOUT_SECONDS` | `30` | Per-request timeout. |
| `PROCUREMENTOPS_MCP_HOST` | `127.0.0.1` | Bind host for HTTP/SSE transports. |
| `PROCUREMENTOPS_MCP_PORT` | `8020` | Bind port for HTTP/SSE transports. |
| `CHHAYA_MCP_API_KEY` | — | Agent's key (else `CHHAYA_API_KEY`). |

## Running

```bash
# 1. ProcurementOps backend (loads .env so MongoDB/Gemini/auth are active)
make procurementops-run

# 2a. MCP server over stdio (local agents / Claude Desktop)
make procurementops-mcp

# 2b. MCP server over streamable-http on :8020 (ADK / remote agents)
make procurementops-mcp-http
```

### Connect from Claude Desktop (stdio)

```json
{
  "mcpServers": {
    "procurementops": {
      "command": "/absolute/path/to/venv/bin/python",
      "args": ["-m", "business_systems.procurementops.mcp.server"],
      "cwd": "/absolute/path/to/Chhaya",
      "env": { "CHHAYA_API_KEY": "<key>" }
    }
  }
}
```

### Connect from Google ADK (streamable-http)

See `business_systems/procurementops/mcp/adk_connector.py` —
`build_procurementops_toolset()` returns an ADK `MCPToolset` pointed at the
running HTTP server, ready to attach to a Gemini agent in Phase 34.

## Connectivity proof

`make mcp-handshake` spawns the server over stdio, performs a real MCP
handshake, lists the tools, and exercises a read (`get_dashboard`) plus the
governed PO attempt against the running backend — verifying the path
`MCP client → MCP server → authenticated ProcurementOps API → Agent BlackBox
governance → live state`.

```bash
CHHAYA_API_KEY=<key> make mcp-handshake
```
