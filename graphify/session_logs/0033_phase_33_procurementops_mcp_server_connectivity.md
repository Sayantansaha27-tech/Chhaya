# Session Log - Phase 33 ProcurementOps MCP Server + Connectivity

Date: 2026-06-04

## Goal

Expose the governed ProcurementOps operations as Model Context Protocol (MCP) tools so the future Gemini + Google ADK agent can operate the procurement system through governed tools — not scripted/event-driven flows (DEC-113). Connectivity foundation for the agent (Phase 34) and onboarding (Phase 35).

## Implemented

### 33.1 MCP server core (935ff35; DEC-117)

- `business_systems/procurementops/mcp/`:
  - `config.py` — env-driven target URL (`PROCUREMENTOPS_MCP_TARGET_URL` / `PROCUREMENTOPS_BASE_URL`), transport host/port (`:8020`), and `resolve_mcp_api_key()` (`CHHAYA_MCP_API_KEY` → `CHHAYA_API_KEY` superkey).
  - `client.py` — `ProcurementOpsClient`, an httpx proxy to the ProcurementOps public API. Forwards `X-API-Key`; targets `/procurementops{path}`. **HTTP 4xx → structured `{ok:false,status,error}`** (a governance block / validation error is agent-actionable data, not an exception); connection failure → `ProcurementOpsUnavailable`.
  - `server.py` — `build_server()` FastMCP server with ~51 curated tools across the full lifecycle: discovery (dashboard/notifications/vendors/PRs/requisitions/POs/budgets/inventory/receipts/invoices/RFQs/history/case-story), PR lifecycle, governed PO loop (attempt/submit/approve via the audited `/blackbox` routes + assess/remediate/orchestrate), approvals & budget reservation, vendors, procure-to-pay (receive/invoice/match/pay), sourcing (RFQ/quote/compare/award). Monkeypatchable client singleton. `main()` runs stdio / streamable-http (`--http`) / sse (`--sse`).
- 10 unit tests: tool→route mapping via a fake client; client 4xx→structured error, prefixed URL + key header, no-key, unavailable.

### 33.2 / 33.3 Connectivity + ADK + docs (7cd3d24)

- `adk_connector.py` — `build_procurementops_toolset()` returns an ADK `MCPToolset` for the streamable-http endpoint with the agent's `X-API-Key` on the transport; ADK imported lazily; testable `build_connection_params()`.
- `scripts/mcp_handshake.py` (`make mcp-handshake`) — spawns the server over stdio, real MCP handshake, lists tools, runs a read + the governed PO attempt against the live backend.
- Makefile: `procurementops-mcp` (stdio), `procurementops-mcp-http` (:8020), `mcp-handshake`.
- `business_systems/procurementops/docs/procurementops_mcp_server.md` — tools, transports, env, API key, Claude Desktop + ADK wiring, governance/boundary rationale.
- `requirements.txt`: pin `mcp>=1.27`, `google-adk>=1.33`.
- +2 ADK connector tests (url + key header).

## Design (DEC-117)

The MCP server is a **thin governed proxy, not a new privileged path**: every tool calls an existing ProcurementOps route, so authentication, RBAC / segregation of duties, and Agent BlackBox governance are all enforced server-side. The agent presents a real (optionally role-scoped) `X-API-Key`. Spend-commit tools use the audited `/blackbox/...` PO routes so every commit is governed and recorded. A 4xx is returned as structured data so the agent can remediate and retry — but the block is never softened in the MCP layer.

## Boundary

`business_systems/procurementops/mcp/` imports only `shared/*`, `httpx`, and `mcp` (ADK lazily in `adk_connector.py`). It does not import the ProcurementOps backend app or Agent BlackBox. `make boundary-check` green.

## Validation

- MCP suite 12 tests; full ProcurementOps suite 143; boundary green; mcp/ + handshake compile clean.
- Live end-to-end via `mcp-handshake` against the running backend: handshake ok (server `procurementops` v1.27.1), **51 tools** exposed, `get_dashboard` returned live KPIs, and the governed `attempt_create_purchase_order` on PREQ-001 was evaluated by Agent BlackBox (allow, governance result `PROC-GOV-0001`) — proving `MCP client → MCP server → authenticated ProcurementOps API → Agent BlackBox governance → live state`. (Confirmed auth is enforced: the same POST without a key returns 401.)

## Graphify

Updated current_state, phase_registry (Phase 33 + Active/Next), decision_log (DEC-117), api_registry (Phase 33 MCP tool surface), component_registry (4 components), entity_registry (server name, `CHHAYA_MCP_API_KEY`, tool-name contract), constraints (Phase 33 MCP connectivity constraint), project_graph.json (v33, +8 nodes / +15 edges), README pointer, and this session log.

## Next

Phase 34 — Gemini + Google ADK procurement agent: attach the MCP toolset to an `LlmAgent`, give it the procurement operator persona, and let it operate ProcurementOps (observe → plan → act → remediate-on-block → retry) through the governed tools. No hardcoded workflows. Then Phase 35 onboarding.
