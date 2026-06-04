# Graphify Developer Memory

Graphify is the repo-level developer memory system for Agent BlackBox.

It is not production app memory, not MongoDB memory, not a user-facing feature, not runtime agent memory, and not a UI component. It exists so Codex and future coding agents preserve product purpose, hackathon constraints, canonical names, phase status, architecture decisions, planned components, data models, and open questions.

## Current Phase

- Product: Agent BlackBox (with ProcurementOps as the governed business system)
- Phase: Phase 33 - ProcurementOps MCP Server + Connectivity (completed 2026-06-04)
- App code status: ProcurementOps is a genuinely usable end-to-end procurement system (procure-to-pay spine, weighted RFQ comparison, dashboard, Operations Console) and now exposes its governed operations as ~51 MCP tools (`business_systems/procurementops/mcp/`) — thin proxies to the existing routes, so auth + RBAC + Agent BlackBox governance apply (no privileged path). ADK `MCPToolset` connector ready for the Phase 34 agent. See `current_state.md` / `phase_registry.md` for authoritative status.
- Next phase: Phase 34 - Gemini + Google ADK procurement agent operating ProcurementOps through the MCP tools (governed; no hardcoded workflows), then Phase 35 onboarding

## Product Boundary

Agent BlackBox is a domain-agnostic governance runtime for action-taking agents.

The old RefundOps proof flow is legacy/proof-of-concept material, not the core product path. Future work should preserve this boundary:

```text
Agents attempt actions.
Agent BlackBox records, evaluates, and generates controls.
Business systems and scenarios integrate later.
```

## Before Future Coding Tasks

Codex must read:

1. `graphify/product_memory.md`
2. `graphify/constraints.md`
3. `graphify/current_state.md`
4. `graphify/entity_registry.md`
5. `graphify/codex_rules.md`

## After Meaningful Future Changes

Codex must update Graphify automatically after meaningful changes, including:

- new source files or folders,
- new components,
- new API routes,
- new data models,
- dependencies,
- architecture decisions,
- phase changes,
- scope changes,
- resolved questions,
- renamed entities,
- implemented features.

Do not wait for the user to ask, "Update Graphify."

## File Index

- `product_memory.md` - product purpose, pitch, demo story, MVP loop, what the product is and is not
- `constraints.md` - runtime AI, MongoDB, MongoDB MCP, deployment, MVP, and integration constraints
- `decision_log.md` - locked product and architecture decisions
- `entity_registry.md` - canonical product and data names
- `component_registry.md` - planned conceptual UI and system components
- `phase_registry.md` - phased roadmap and active phase
- `api_registry.md` - implemented and planned backend API routes
- `data_model_registry.md` - conceptual data models, not database code
- `codex_rules.md` - mandatory rules for future Codex sessions
- `current_state.md` - current phase, implementation status, and next phase
- `open_questions.md` - known unresolved questions and current preferences
- `project_graph.json` - graph of product concepts and relationships
- `session_logs/` - chronological Graphify memory updates
