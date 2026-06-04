# Session Log - Phase 34 Gemini + Google ADK Procurement Operations Agent

Date: 2026-06-04

## Goal

Build the autonomous procurement-operations agent: Gemini (via Google ADK) that operates ProcurementOps through the governed MCP tools (Phase 33) — observe, plan, act, remediate-on-block, retry — with no hardcoded workflows (DEC-113, DEC-118).

## Implemented (commit f993fc4)

`business_systems/procurementops/agent/`:

- `config.py` — `agent_model()` (`PROCUREMENT_AGENT_MODEL` → `GEMINI_MODEL` → `gemini-3.1-pro-preview`) and `ensure_gemini_env()` which mirrors the project's `GEMINI_API_KEY`→`GOOGLE_API_KEY` for ADK API-key mode, or validates Vertex (`GOOGLE_GENAI_USE_VERTEXAI` + project). The repo's live setup is Vertex (`GCP_PROJECT_ID`, `GOOGLE_CLOUD_LOCATION=global`).
- `persona.py` — the operator persona + operating procedure: observe before acting; never invent IDs; a governance block is information → inspect / remediate / `orchestrate_remediation` → retry; payments Finance-only + 3-way match first; compare-then-award. This is the agent's only program.
- `agent.py` — `build_procurement_agent()` returns an ADK `LlmAgent` (`procurement_ops_agent`) with the persona + the ProcurementOps MCP toolset (Phase 33 connector). ADK + toolset imported lazily; `tools` injectable for tests.
- `runner.py` — `run_task()` drives an `InMemoryRunner` (session + event stream) and renders an `AgentRunResult` (tool calls + final text). `AgentNotConfigured` when Gemini is unset.
- CLI `scripts/run_procurement_agent.py` + `make procurement-agent TASK=...`.
- Docs `business_systems/procurementops/docs/procurementops_agent.md`.

## Design (DEC-118)

A single Gemini ADK agent whose only program is the persona; it acts **only** through the governed MCP tools, so auth + RBAC + Agent BlackBox governance apply to everything it does and every action lands on the existing timeline/case-story. No hardcoded workflows, no event-driven scenarios.

## Boundary

`agent/` imports only the ProcurementOps MCP connector, ADK, google-genai, and `shared/*` (never the backend app or Agent BlackBox). `make boundary-check` green.

## Validation

- 6 hermetic tests (`test_adk_procurement_agent.py`): persona carries the governance guardrails; `ensure_gemini_env()` mirrors the key / handles Vertex / unconfigured; model override precedence; agent wiring (name/model/tools/instruction) — no network, tools injected.
- Full ProcurementOps suite 151; boundary green; agent + CLI compile clean.
- **Live end-to-end** (best effort, read-only task): started the MCP streamable-http server on :8020; ran the agent with the repo's Vertex env on "Check the dashboard and notifications and tell me what needs attention." The agent called `get_dashboard()` and `get_notifications()` via ADK → MCP → governed `:8010` → live state, and Gemini (Vertex) produced a correct summary (rice out of stock, 4 open POs, 1 open RFQ, 0 pending approvals/blocked/invoices). Proves `Gemini → ADK → MCP tools → governed ProcurementOps API → live state → reasoning`. The governed **write** path (block → remediate → retry) is already proven by the Phase 33 handshake; full per-agent write auth + an operator run surface are Phase 35+ (Q36 residual).

## Naming note

Test named `test_adk_procurement_agent.py` to avoid colliding with the pre-existing `test_procurement_agent.py` (the deterministic backend `ProcurementAgent`). The new agent (`procurement_ops_agent`) is the autonomous ADK operator, distinct from that deterministic agent.

## Graphify

Updated current_state, phase_registry (Phase 34 + Active/Next), decision_log (DEC-118), api_registry (already covered the MCP surface in Phase 33), component_registry (4 agent components), entity_registry (agent name + `PROCUREMENT_AGENT_MODEL`), constraints (Phase 34 agent constraint), open_questions (Q36 resolved + Q37 onboarding opened), project_graph.json (v34, +7 nodes / +11 edges), README pointer, agent doc, and this session log.

## Next (paused for today)

Phase 35 — Onboarding (the user is the first customer): stand up a new operator's procurement world (vendors, budgets, inventory/SKUs, roles/keys) and connect the agent, without editing seed files. Then Cloud Run deployment + demo video for submission.
