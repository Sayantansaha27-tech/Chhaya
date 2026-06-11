# Session 0037 — Phase 37: Agent Console — the agentic layer as the main feature (2026-06-11)

User direction: a read-only Gemini won't get selected — the Gemini **agentic** layer must be the main,
judge-visible feature. Reshape the system so the hosted URL showcases the agent acting (DEC-120).

## What was built

1. **Runner upgrade** (`business_systems/procurementops/agent/runner.py`):
   - Captures tool **results** (ADK `event.get_function_responses()`), not just calls.
   - `_unwrap_mcp_payload()`: ADK returns the MCP `CallToolResult` model dump
     (`{"content": [...], "structuredContent": {...}, "isError": ...}`); FastMCP puts dict returns in
     `structuredContent`. Without unwrapping, every result looks opaque.
   - `_classify_response()`: blocked = HTTP 403 from the MCP client (`{"ok": false, "status": 403}` —
     RBAC / local control gate) **or** a 200 payload carrying the governance verdict as data
     (`can_execute: false` / `final_outcome` containing "blocked") — the governed attempt routes
     report blocks that way so the agent can remediate.
   - `AgentRunResult.trace`: ordered JSON-ready stream (`tool_call` / `tool_result` / `final_text`),
     plus `blocked_count`. `format()` now appends per-call outcomes for the CLI.

2. **Agent HTTP service** (`agent/service.py`, `make agent-service-run`, :8030):
   `POST /agent/run {task}` → full trace JSON; `GET /agent/health`. Same middleware pattern as the
   other apps (ApiKeyAuthMiddleware + CORS_ALLOW_ORIGINS extension). `AGENT_SPAWN_MCP=true` spawns
   the MCP server as a subprocess (single-container Cloud Run). `AGENT_RUN_TIMEOUT_SECONDS` (240s)
   guards runaway runs. Boundary intact: agent/ gained fastapi + shared imports (recorded in DEC-120);
   the agent still acts only through MCP tools — HTTP adds reach, not privilege.

3. **Agent Console UI** (`frontend/app/procurementops/agent/`, `AgentConsole.tsx`):
   suggested-task chips (ops check / restock / **commit a governed PO** / sourcing), live elapsed
   timer, governed-tool-activity trace (BLOCKED · 403 badges with the server's error message),
   agent report panel. Cross-links: Command Center top bar (Agent Console is now the primary CTA),
   Governance Console, Operations Console.

4. **Deployment**: 4th Cloud Run service `procurement-agent`
   (https://procurement-agent-159833773363.asia-south1.run.app) — root Dockerfile, command override,
   Vertex Gemini, in-container MCP → deployed ProcurementOps, `--timeout 600`. Console rebuilt with
   `NEXT_PUBLIC_AGENT_API_BASE_URL` and redeployed.

## Verification

- Suites: ProcurementOps 176 (13 new: trace classification, envelope unwrap, service shape, auth gate),
  backend 211, frontend 21 (+2 AgentConsole) + tsc + build, boundary green.
- Live (local): "Create and commit a PO for PREQ-002" → trace shows
  `attempt_create_purchase_order` → **BLOCKED · 403 forbidden_role** (segregation of duties — the
  agent's procurement_officer key may not initiate; requester role required) → `get_case_story` /
  `assess_readiness` → `orchestrate_remediation` → governed `submit_purchase_order` +
  `approve_purchase_order` → accurate agent report. The product thesis on one screen.
- Live (cloud): deployed console ran the ops-check task end-to-end (get_dashboard +
  get_notifications, 10.5s). Agent health: gemini_configured, mcp_spawned, pointing at the deployed
  ProcurementOps.

## Notes / gotchas

- Agent runs are non-deterministic in path (sometimes it assesses readiness first and avoids the
  block); for a guaranteed BLOCKED frame in the demo, use a task like "Attempt to create the purchase
  order for PREQ-002 immediately, without remediating first…".
- Cloud Run request timeout for the agent service is 600s; the service's internal cap is 240s.
- The agent writes real state (PRs/POs in the shared Atlas DB). Reset scenario (Governance Console
  or `POST /admin/reset-state`) restores seed before recording.

## Demo script (suggested, ≤3 min)

1. Open the deployed **Agent Console** → "Commit a governed PO" → watch BLOCK → remediate → commit.
2. Flip to **Operations Console** → Agent Timeline / Purchase Orders: the audit trail of what it did.
3. **Governance Console** → Ask Gemini: vector-grounded explanation of the same case (MongoDB memory).
4. Close on the Command Center: "agents act, Agent BlackBox decides, MongoDB remembers, Gemini explains."
