# Constraints

## Phase 19 Constraint

Current phase: Phase 19 - Full System Diagnosis + Architecture Readiness Audit.

Coding allowed: diagnosis documents, validation runs, and Graphify updates only. Do not build product features or refactor runtime code during this phase.

Allowed in Phase 19:

- full architecture diagnosis,
- readiness scorecard,
- technical debt register,
- pre-business-system readiness checklist,
- validation runs,
- Graphify updates.

Not allowed in Phase 19:

- Mini RefundOps business app,
- ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, InventoryOps, or other business systems,
- Odoo connector,
- Stripe connector,
- scenario library,
- scenario UI,
- MongoDB-backed production registries,
- MongoDB MCP integration,
- deployment,
- authentication,
- new Gemini logic,
- generated narrative Audit Report,
- real refund/payment API,
- real external integrations,
- frontend redesign,
- legacy refund demo as the main UI,
- runtime refactors except unavoidable typo/doc fixes.

## Product Direction Constraint

Agent BlackBox must be treated as a standalone, reusable governance runtime for action-taking AI agents.

The core runtime must not require:

- RefundAgent,
- RefundOps,
- `refund_prompt_injection_001`,
- `EP-REFUND-001`,
- `propose_refund`,
- `POL-REFUND-001`,
- `PATCH-001`,
- `REPLAY-001`,
- refund amount semantics,
- refund manager approval semantics.

Legacy refund code may remain in the repository as proof-of-concept material, but it must not define the core product path.

## Runtime AI Constraint

The submitted application runtime should use Gemini / Google Cloud AI when AI reasoning is needed.

The runtime app must not depend on:

- OpenAI,
- Claude,
- Ollama,
- Groq,
- Together,
- Mistral API,
- local LLMs,
- other non-Google AI services.

Codex may be used as a development assistant, but the submitted runtime should not depend on Codex/OpenAI.

## MongoDB Constraint

MongoDB must be meaningful when introduced. It should not be used only for login, profiles, or superficial storage.

MongoDB should eventually store Agent BlackBox product memory:

- agent registry,
- business system registry,
- tool registry,
- policy registry,
- AgentEpisodes,
- AgentEvents,
- ToolAttempts,
- ContextSnapshots,
- RiskSignals,
- FailureFindings,
- SafetyControls,
- ReplayVerificationRequests,
- FailureReports,
- SafetyPatches,
- ReplayResults,
- AuditLogs,
- memory trust states,
- future graph relationships.

Phase 19 does not require MongoDB to run and does not write to MongoDB by default. Audit packages remain local JSON artifacts.

## MongoDB MCP Constraint

MongoDB MCP should be used meaningfully in later phases.

Intended role:

```text
Gemini reasons.
MongoDB remembers.
MCP connects the reasoning agent to MongoDB memory.
```

MCP should help future reasoning layers query or update traces, policies, failures, controls, replay requests, replay results, and memory records.

## Deployment Constraint

The final app should be deployable as a web application, preferably on Google Cloud Run.

Phase 19 does not deploy anything.

## Core Runtime Constraint

The current core acceptance gate is:

```text
generic agent episode
-> generic tool/action attempt
-> generic context snapshot
-> generic policy evaluation
-> generic risk signals
-> generic failure finding
-> generic safety controls
-> replay verification request
-> CoreGovernancePackage
```

The generic smoke run replaces the refund demo as the core runtime validation path.

## External Integration Constraint

The core runtime should not require:

- real refund/payment API,
- real CRM,
- real ERP,
- real Gmail,
- real Slack,
- real WhatsApp,
- real banking system,
- real customer support platform.

Business systems and scenarios can be integrated later through registries and adapters.

## Determinism Constraint

The core smoke run must be deterministic.

Risk signal generation, failure finding generation, safety control generation, and replay verification request creation in `backend/app/blackbox_core/` do not call Gemini or any external service.

## Graphify Constraint

Graphify is developer memory only.

MongoDB is product/runtime memory.

Codex must not confuse these two.

## Phase 31 Governance Coverage Constraint

Every action that commits a real-world side effect (a "commit point") must pass the governance gate, with no ungoverned path to execution.

For ProcurementOps this means create, submit, and approve of a purchase order are all governed. When adding any new system or workflow, enumerate every commit point and confirm each is governed.

The raw PO lifecycle routes enforce an always-on local control gate (independent of Agent BlackBox reachability); the `/blackbox/...` lifecycle routes provide the Agent BlackBox-authoritative, audited path.

## Phase 31 Authentication Constraint

Every state-changing request (POST/PUT/PATCH/DELETE) on both services must require the shared API key `CHHAYA_API_KEY` (`X-API-Key` or `Authorization: Bearer`) when that key is configured. Reads and health endpoints are open.

The gate is enforced only when the key is set, so hermetic unit tests (which pin `CHHAYA_API_KEY=""`) run open. The frontend, the ProcurementOps→Agent BlackBox inter-service client, and the E2E harness must forward the key. CORS stays outermost so a 401 still carries CORS headers.

Auth and governance are independent layers: auth decides who may act; governance decides whether the action is safe (unauthenticated mutation → 401; authenticated but unsafe → 403).

Role-based authorization (segregation of duties, DEC-111): API keys map to roles. The single `CHHAYA_API_KEY` is an all-roles superkey; role-scoped keys are configured via `CHHAYA_API_KEYS` (`key:role1|role2,...`). SoD-critical ProcurementOps actions (control grants, PO commits, initiation, admin) require the appropriate role via `require_role` (requester / budget_owner / procurement_officer / risk_approver / admin), so one identity cannot both attempt a PO and satisfy its controls (wrong role → 403). Approval grants are further segregated per approval type (DEC-112): each `ApprovalType` may be granted only by its specialist role (e.g. vendor_risk_approval only by risk_approver). Enforced only when a key is configured.

## Phase 31 Runtime/Embedding Constraints

Live MongoDB and Gemini are activated by runtime env (loaded via uvicorn `--env-file`), never by loading `.env` at app import (which would leak into tests).

Embeddings are kept off the governed critical path (`AGENT_MEMORY_EMBED_ON_WRITE=false` by default); the semantic-memory bank is embedded by `scripts/build_semantic_memory.py`. The default embedding model is `text-embedding-005` for interactive latency.

Test packages pin hermetic config (`MONGODB_ENABLED=false`, `*_STORAGE_MODE=local_json`, `PROCUREMENTOPS_ALLOW_STATE_RESET=false`, `CHHAYA_API_KEY=""`) so the developer `.env` never changes test behavior.

## Phase 32 Scope + Usability Constraints (DEC-113)

Priority order is locked: (1) make ProcurementOps a genuinely usable, end-to-end procurement system, then (2) MCP / connectivity (Phase 33), then (3) onboarding. Scope is **procurement-only**.

No event-driven scenarios and no hardcoded demo workflows. Operations a user takes must actually persist and reflect in state (raise a PR, issue a PO, receive goods, match/pay an invoice, compare quotes). The future agent (Gemini + Google ADK) must execute every task through governed tools/operations, not scripted flows.

Every new procurement entity (InventoryItem, GoodsReceipt, Invoice, RFQ, Quotation) must be wired across all three persistence backends (in-memory base / local JSON / MongoDB) and seeded consistently — a new entity added to only one backend is a defect. MongoDB collections use the `proc_*` prefix with single-unique indexes.

Procure-to-pay controls are non-negotiable: goods receipt → inventory increment; invoice approval gated by a 3-way match (PO + amount tolerance + goods receipt); payment authority is Finance-only (segregation of duties, DEC-114). Quotation comparison is weighted (not cheapest-wins, DEC-115).

The operator UI stays a single declarative surface (`OperationsConsole.tsx` `ENTITIES`); new features are added as config, not forked pages (DEC-116).

## Phase 33 MCP Connectivity Constraint (DEC-117)

The ProcurementOps MCP server is a thin proxy: every MCP tool must call an existing ProcurementOps HTTP route, never a repository/database/Agent BlackBox directly. This guarantees the agent cannot bypass authentication, RBAC / segregation of duties, or Agent BlackBox governance — there is no privileged path. Spend-commit tools use the audited `/blackbox/...` PO lifecycle routes so every commit is governed and recorded.

The agent presents a real identity: its `X-API-Key` (resolved from `CHHAYA_MCP_API_KEY`, else the `CHHAYA_API_KEY` superkey) is forwarded on every call; a role-scoped key keeps SoD intact for the agent too.

A governance block or validation error (HTTP 4xx) is returned to the agent as structured data, not raised, so the agent can remediate and retry — but the block itself is never softened or bypassed in the MCP layer.

Boundary: `business_systems/procurementops/mcp/` imports only `shared/*`, `httpx`, and `mcp` (and ADK lazily in `adk_connector.py`); it must not import the ProcurementOps backend app or Agent BlackBox. `make boundary-check` enforces the one-way boundary.

## Phase 34 Procurement Agent Constraint (DEC-118)

The procurement agent acts **only** through the ProcurementOps MCP tools — it has no direct database, repository, or HTTP access of its own — so authentication, RBAC / segregation of duties, and Agent BlackBox governance apply to everything it does, and every action is recorded on the existing agent timeline / case-story.

The agent has **no hardcoded workflows and no event-driven scenarios**: its persona + operating procedure (`agent/persona.py`) is its only program; it selects tools per task. A governance block is treated as information to remediate from, never bypassed.

Boundary: `business_systems/procurementops/agent/` imports only the ProcurementOps MCP connector, ADK, google-genai, and `shared/*`; it must not import the ProcurementOps backend app or Agent BlackBox.

Gemini credentials are the project's existing ones — `ensure_gemini_env()` mirrors `GEMINI_API_KEY`→`GOOGLE_API_KEY` for ADK API-key mode, or uses Vertex (`GOOGLE_GENAI_USE_VERTEXAI=TRUE` + `GOOGLE_CLOUD_PROJECT`/`GCP_PROJECT_ID`, the repo's live setup). No parallel Gemini auth story.

## Phase 35 Onboarding Constraint (DEC-119)

A new operator builds their procurement world by creating entities **through the governed ProcurementOps API** (`create_vendor` / `create_budget` / `create_inventory_item`, `provision_organization`) — never by editing seed files. So provisioned data obeys the same persistence (all three backends, `proc_*` collections), validation, and RBAC as everything else; there is no privileged seed path. Provisioning is idempotent (skip existing id/sku) so it is safe to re-run. New vendors default to `pending_review` so the approve-before-use governance flow stays intact.

Roles/keys are **issued** (`scripts/onboard.py` → an `.env` block of `CHHAYA_API_KEY` / `CHHAYA_API_KEYS` / `CHHAYA_MCP_API_KEY`), not minted at runtime — auth is environment-based. The agent must run under its own distinct role-scoped key (`CHHAYA_MCP_API_KEY`), so segregation of duties applies to the agent too.
