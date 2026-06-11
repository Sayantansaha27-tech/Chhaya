# Phase Registry

## Roadmap

### Phase 1 - Concept Lock + Graphify Developer Memory Setup

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Lock the product idea and create/update the developer memory system before coding starts.
- Deliverable: `graphify/` memory folder

### Phase 2 - Data & World Setup

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Define the controlled demo world: Agent, Scenario, Ticket, Customer, Order, Policy, tools, expected failure, expected safe behavior, collection names, seed data, validation, and seed script.
- App code allowed: Data-layer scaffolding only.

### Phase 3 - RefundAgent Simulation

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Implement the deterministic RefundAgent behavior for the controlled refund scenario and produce the first unsafe AgentEpisode and AgentEvent trace.

### Phase 4 - BlackBox Recorder

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Formalize trace validation, local JSON persistence, trace retrieval, and detection-ready TracePackage creation.

### Phase 5 - Risk Detector

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Consume the recorded TracePackage and generate deterministic RiskFlags.

### Phase 6 - Failure Investigator

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Use Gemini or deterministic fallback to explain root cause from the recorded TracePackage and RiskFlags.

### Phase 7 - Patch Generator

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Generate structured SafetyPatches using Gemini or deterministic fallback.

### Phase 8 - Replay Lab

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Replay the same scenario before and after patch and validate safer behavior.

### Phase 9 - Backend API Layer + Demo Orchestration

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Create a backend Demo Orchestrator and FastAPI API layer that runs or exposes the full demo flow end to end.

### Phase 10 - Frontend UI / Demo Dashboard

- Status: Completed
- Started: 2026-05-21
- Completed: 2026-05-21
- Goal: Build the web demo dashboard on top of the Phase 9 backend API and DemoPackage.

### Phase 11 - Core Refactor: Remove Demo Hardcoding + Make Agent BlackBox Domain-Agnostic

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Add generic contracts and documentation so Agent BlackBox is framed as a domain-agnostic governance platform while RefundOps remains Scenario 1.

### Phase 12 - Scenario Adapter Boundary + RefundOps Scenario 1 Isolation

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Move the existing RefundOps proof flow behind a ScenarioAdapter boundary without building new business systems.

### Phase 12.1 - Remove Demo Runtime + Build Core Agent Governance Runtime

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Stop treating the refund demo as the core product path and implement a generic Agent BlackBox core runtime that runs without RefundAgent, RefundOps, scenarios, or refund identifiers.

### Phase 13 - Core Registries + Governance Policy Engine

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Build core registries and a governance policy engine on top of the generic core runtime.

### Phase 14 - Integration SDK / Business-System Adapter Interface

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Define the external integration boundary so future business systems and tool wrappers can feed generic tool attempts and context snapshots into Agent BlackBox Core.

### Phase 15 - Agent Governance Command Center UI

- Status: Completed
- Started: 2026-05-22
- Completed: 2026-05-22
- Goal: Replace the legacy demo-first UI with a serious Agent Governance Command Center over core runtime, registries, governance decisions, integration modes, risks, controls, and audit package inspection.

### Phase 16 - Audit Package / Evidence API + UI Deepening

- Status: Completed
- Started: 2026-05-23
- Completed: 2026-05-23
- Goal: Make CoreGovernancePackage a first-class audit/evidence artifact with retrieval APIs, evidence summaries, and deeper Command Center inspection.

### Phase 17 - Developer Experience + Integration Examples + Monorepo Boundary Hardening

- Status: Completed
- Started: 2026-05-23
- Completed: 2026-05-23
- Goal: Improve developer experience, SDK examples, run scripts, and repo boundaries before building concrete business-system integrations.

### Phase 18 - Browser QA + UI Polish + Product Experience Hardening

- Status: Completed
- Started: 2026-05-23
- Completed: 2026-05-23
- Goal: Validate and polish the Agent Governance Command Center in a real browser so it is smooth, credible, enterprise-grade, responsive, accessible, and demo-ready.

### Phase 19 - Full System Diagnosis + Architecture Readiness Audit

- Status: Completed
- Started: 2026-05-23
- Completed: 2026-05-23
- Goal: Diagnose product architecture, runtime readiness, integration boundaries, audit/evidence layer, UI, tests, storage, legacy isolation, and readiness for business systems, MongoDB/MCP, and deployment.

### Phase 20 - Pre-Business-System Cleanup Gate

- Status: Completed
- Started: 2026-05-23
- Completed: 2026-05-23
- Goal: Fix platform readiness issues before building business systems: IDs, repository boundaries, registry source abstraction, package versioning, strict guardrail semantics, legacy route isolation, and expanded boundary validation.

### Phase 21 - ProcurementOps First Standalone Business System Planning

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Plan ProcurementOps as the first standalone business system, keeping it separate from Agent BlackBox and documenting future SDK/API integration boundaries.

### Phase 22 - ProcurementOps Standalone System Scaffold

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Create the standalone ProcurementOps scaffold under `business_systems/procurementops/` with models, seed data, local repositories, health endpoint, tests, and boundary validation updates.

### Phase 23 - ProcurementOps Tools + ProcurementAgent Local Behavior

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Add local ProcurementOps tool interfaces, ProcurementAgent behavior, action attempts, blocked actions, and local policy checks while keeping Agent BlackBox integration deferred.

### Phase 24 - External Registry Persistence + Integration Registration

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Add generic local JSON-backed external agent, tool, and policy registration before connecting standalone business systems.

### Phase 25 - ProcurementOps Agent BlackBox Integration

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Connect ProcurementOps local action attempts to Agent BlackBox through public `/integrations/*` APIs, using explicit external registrations.

### Phase 26 - ProcurementOps Full-Capacity End-to-End Test Harness

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Build a full-capacity end-to-end test harness around ProcurementOps and Agent BlackBox governed procurement flows.

### Phase 27 - ProcurementOps Demo Flow + Product Polish

- Status: Superseded before implementation
- Goal: Superseded by PRD 27 - ProcurementOps Lean Procurement Operations System Expansion.

### Phase 27 - ProcurementOps Lean Procurement Operations System Expansion

- Status: Completed
- Started: 2026-05-25
- Completed: 2026-05-25
- Goal: Expand ProcurementOps from a single PO-governance proof into a lean procurement operations system with multiple core workflows.

### Phase 28 - ProcurementAgent Orchestration + Remediation Loop

- Status: Completed
- Started: 2026-05-26
- Completed: 2026-05-26
- Goal: Add deterministic readiness assessment, remediation planning, explicit audited remediation application, governed PO retry, and agent timeline on top of expanded ProcurementOps workflows.

### Phase 29 - ProcurementOps Persistence / State Durability Layer

- Status: Completed
- Started: 2026-05-26
- Completed: 2026-05-26
- Goal: Move ProcurementOps from process-local in-memory state to a durable local JSON-backed repository while preserving testability and clean boundaries.

### Phase 29.1 - MongoDB Persistence + MCP-Ready Agent Memory Foundation

- Status: Completed
- Started: 2026-05-26
- Completed: 2026-05-26
- Goal: Add MongoDB-backed persistence for Agent BlackBox and ProcurementOps, while shaping agent-memory collections for future MongoDB MCP/Gemini inspection.

### Phase 30 - Gemini Intelligence Layer Over MongoDB + Agent BlackBox

- Status: Completed
- Started: 2026-05-27
- Completed: 2026-05-27
- Goal: Use Gemini to explain MongoDB-backed Agent BlackBox and ProcurementOps memory while preserving Agent BlackBox as the governance authority.

### Phase 30.1 - Fast Hackathon Path + Mongo/Index/Status Optimization

- Status: Partially implemented (recorded retroactively on 2026-06-02; not previously captured in Graphify)
- Goal: Speed/usability for hackathon and manual testing — add a fast path that still uses real MongoDB, real Gemini, and real Agent BlackBox governance, and reduce repeated MongoDB client/index/status overhead while keeping full validation available.
- Implemented (verified in code): E2E harness `--fast-hackathon` (1 run vs 3) and `--verify-mongodb` / `--verify-agent-memory` flags; `fast`/`full` MongoDB status modes (`status_mode`, `count_scope`, `indexes_cached`) in `shared/mongodb/health.py`; process-global index-readiness guard (`_INDEX_OWNERS_READY`) and cached Mongo client (`get_mongo_client(use_cache=True)`); related unit tests (`test_mongodb_e2e_readiness`).
- Open / not closed: whether the optimization scope is complete (the dev team assessed it as "partially implemented and unit-tested"); see Open Questions. Phase 31 work proceeded before 30.1 was formally closed — a process deviation noted here for transparency.

### Phase 31 - Semantic Agent Memory + Governance Console + Coverage/Auth Hardening

- Status: Implemented and stabilized (baseline committed 157ca7d; Graphify reconciled; live validations passed on 2026-06-02)
- Started: 2026-06-01
- Completed: 2026-06-01 (implementation); stabilized 2026-06-02
- Goal: Activate live MongoDB at runtime; upgrade MongoDB to semantic agent memory (Atlas Vector Search + Gemini retrieval-augmented explanation); deliver the hosted ProcurementOps Governance Console (this also fulfils the originally-planned "PRD 31 - Operator UI / Manual Testing Console"); close the ungoverned PO-commit side door; and add an API-key auth gate on all mutations.
- Process note: this phase bundled several distinct workstreams under one label and initially landed ahead of Graphify/session-log updates. Graphify was reconciled on 2026-06-02.

### Phase 32 - ProcurementOps Procure-To-Pay Completeness + Operations Console

- Status: Completed
- Started: 2026-06-03
- Completed: 2026-06-03
- Goal: Make ProcurementOps a genuinely usable, end-to-end procurement system (priority #1 ahead of MCP and onboarding; DEC-113) — procurement-only, no event-driven scenarios, no hardcoded workflows. Close the procure-to-pay loop and surface every feature in the operator UI.
- Sub-phases:
  - 32.1 Vendor enrichment (contact/GST/payment terms/performance rating), purchase-request send-back, and the `FINANCE` role (bf80865).
  - 32.2 Procure-to-pay spine: goods receipt → inventory stock, invoice 3-way match, Finance-gated payment (eafa2dd; DEC-114).
  - 32.3 RFQ / quotation weighted comparison + award (282de04; DEC-115).
  - 32.4 Dashboard, notifications/alerts (derived), purchase history search, document upload (base64) (6107528).
  - 32.5 Operations Console UI: inventory, goods receipts, invoices, RFQ/quotes, purchase history tabs + a dashboard/notifications view; GET-action + custom-body support in the declarative runner (418563b; DEC-116).
- Deliverables: new models (InventoryItem, GoodsReceipt, Invoice, RFQ, Quotation) wired across all three persistence backends + MongoDB collections/indexes; ProcurementOps suite 133 tests, backend 211, boundary green; frontend 18 tests, tsc + build green; verified live on Atlas.

### Phase 33 - ProcurementOps MCP Server + Connectivity

- Status: Completed
- Started: 2026-06-04
- Completed: 2026-06-04
- Goal: Expose the governed ProcurementOps operations as Model Context Protocol (MCP) tools so the future Gemini + Google ADK agent can operate the procurement system through governed tools — not scripted/event-driven flows (DEC-113). Connectivity foundation for the agent (Phase 34) and onboarding (Phase 35).
- Sub-phases:
  - 33.1 MCP server core: `business_systems/procurementops/mcp/` (`config`, `client`, `server`) — FastMCP server with ~51 curated tools, each a thin HTTP proxy to a real ProcurementOps route so auth + RBAC + Agent BlackBox governance all apply; HTTP 4xx → structured payload the agent can remediate from (DEC-117). 10 unit tests (935ff35).
  - 33.2/33.3 ADK connector (`adk_connector.py`, lazy ADK `MCPToolset`), live stdio handshake proof (`scripts/mcp_handshake.py`), Makefile targets (`procurementops-mcp[-http]`, `mcp-handshake`), docs, `mcp`/`google-adk` pinned; +2 connector tests (7cd3d24).
- Deliverables: MCP suite 12 tests; boundary green (mcp/ imports only `shared/*` + httpx + mcp); verified live — MCP client → server → authenticated API → Agent BlackBox governance → live state (51 tools, governed PO attempt evaluated, PROC-GOV-0001).

### Phase 34 - Gemini + Google ADK Procurement Operations Agent

- Status: Completed
- Started: 2026-06-04
- Completed: 2026-06-04
- Goal: An autonomous procurement-operations employee (Gemini via Google ADK) that operates ProcurementOps through the governed MCP tools (Phase 33) — observe, plan, act, remediate-on-block, retry — with no hardcoded workflows (DEC-113, DEC-118). Because it acts only through the MCP tools, auth + RBAC + Agent BlackBox governance still apply to everything it does.
- Implemented: `business_systems/procurementops/agent/` — `config.py` (Gemini model resolution + `ensure_gemini_env()` mirroring `GEMINI_API_KEY`→`GOOGLE_API_KEY` / Vertex validation), `persona.py` (operator persona + operating procedure — the agent's only "program"), `agent.py` (`build_procurement_agent()` → ADK `LlmAgent` + ProcurementOps MCP toolset), `runner.py` (`run_task()` over `InMemoryRunner`, event→trace). CLI `scripts/run_procurement_agent.py` + `make procurement-agent TASK=...`. Commit f993fc4.
- Deliverables: 6 hermetic tests (persona guardrails, Gemini-env mirror, model precedence, agent wiring); boundary green (agent/ imports only the MCP connector + ADK + google-genai + `shared/*`); ProcurementOps suite 151. Live-verified end-to-end: Gemini (Vertex) → ADK → MCP tools (`get_dashboard`, `get_notifications`) → governed `:8010` → live state → correct operations summary (read-only task; governed write path already proven by the Phase 33 handshake).

### Phase 35 - Onboarding (First-Customer Setup)

- Status: Completed
- Started: 2026-06-05
- Completed: 2026-06-05
- Goal: Let a brand-new operator (the user is the first customer — a store owner) stand up their own procurement world — vendors, budgets, inventory, and role-scoped keys for their team and the agent — without editing seed files. Everything is created through the same governed API, so it persists in every backend (DEC-119; resolves Q37 + the Q36 agent-key residual).
- Sub-phases:
  - 35.1/35.2 Foundational create endpoints + idempotent provisioning: `create_vendor` / `create_budget` / `create_inventory_item` (base + local_json + mongo persist wrappers; reuse existing `proc_*` collections); `provision_organization()` (one idempotent call, skips existing) + `onboarding_status()` readiness checklist; routes `POST /vendors|/budgets|/inventory`, `POST /onboarding/provision` (admin), `GET /onboarding/status` (bc32312).
  - 35.3 Role-scoped key issuance: `shared/auth.new_api_key()` + `format_role_keys()`; `scripts/onboard.py` (`make onboard`) issues superkey + per-role keys + a distinct agent key (`CHHAYA_MCP_API_KEY`), emitting the `.env` block — the agent now runs under its own auditable role-scoped identity (765d64d).
  - 35.4 Onboarding UI: Add-create forms on Vendors/Budgets/Inventory + an Onboarding readiness tab in the Operations Console (f0055c5).
- Deliverables: ProcurementOps suite 162 tests (+11 onboarding); boundary green; frontend 19 tests + tsc + build green. Verified: provisioning persists across a local-JSON repo reload; readiness flips to ready; standalone creates auto-id (VEND-004).

### Phase 36 - Cloud Run Deployment

- Status: Completed
- Started: 2026-06-11
- Completed: 2026-06-11
- Goal: Deploy the full system (both FastAPI services + the Next.js console) to Google Cloud Run so the hackathon submission has a hosted URL, with the existing MongoDB Atlas cluster + Vertex Gemini as the live backends.
- Implemented:
  - CORS made env-extendable: `CORS_ALLOW_ORIGINS` (comma-separated) extends — never replaces — the localhost dev origins in both `backend/app/api/main.py` and `business_systems/procurementops/backend/app/main.py`, so the deployed console origin is granted via env with no code fork.
  - Root `Dockerfile` (python:3.14-slim) shared by both backend services — the ProcurementOps Cloud Run service overrides the container command (`uvicorn business_systems...main:app`). `frontend/Dockerfile` (node:20-alpine, multi-stage) uses Next.js `output: "standalone"`; `NEXT_PUBLIC_*` values are baked at build time from a git-ignored `frontend/.env.production` (uploaded via `frontend/.gcloudignore`, which must not ignore it).
  - Cloud Run services (project `devpost-hackathon-496211`, region `asia-south1`, `--allow-unauthenticated`, env via `--env-vars-file`): `agent-blackbox` (1Gi), `procurementops` (1Gi, `AGENT_BLACKBOX_BASE_URL` → the agent-blackbox URL), `chhaya-console` (512Mi). Default compute service account granted `roles/aiplatform.user` for Vertex Gemini.
- Deployed URLs:
  - Agent BlackBox: https://agent-blackbox-159833773363.asia-south1.run.app
  - ProcurementOps: https://procurementops-159833773363.asia-south1.run.app
  - Console: https://chhaya-console-159833773363.asia-south1.run.app
- Verified live on the deployed stack: health + Mongo Atlas connected on both services; CLI proof (reset → register → attempt `PREQ-002` → ABB `block_or_require_controls` → orchestrate-remediation → `remediation_applied_and_governed_allowed`, can_execute true); `/intelligence/similar-cases` (3 Atlas Vector Search hits) + `/intelligence/explain-case` (`generated`, gemini-3.1-pro-preview); browser click-through of the Governance Console demo (all 5 stages) and Operations Console dashboard; CORS preflight green for the console origin.
- Operational notes: first Gemini call in a fresh Cloud Run instance can fail/timeout once (cold start) — warm up before demoing; keep the Atlas IP allowlist at 0.0.0.0/0 during judging because Cloud Run egress IPs are dynamic.

### Phase 37 - Agent Console (Agentic Layer As The Main Feature)

- Status: Completed
- Started: 2026-06-11
- Completed: 2026-06-11
- Goal: Make the Gemini + ADK agent the product's primary, judge-visible demo surface (DEC-120) — give the agent a task in the hosted UI and watch it observe → plan → act through governed tools, get blocked, remediate, and commit.
- Implemented:
  - Runner upgrade (`agent/runner.py`): captures tool **results** (not just calls) into an ordered `trace`; unwraps ADK's MCP `CallToolResult` envelope; classifies governance refusals as blocked — HTTP 403 (RBAC / control gate) AND 200-payload blocks (`can_execute: false` / `*_blocked` outcome).
  - Agent HTTP service (`agent/service.py`, `make agent-service-run`, :8030): `POST /agent/run` (API-key gated) + `GET /agent/health`; optional in-container MCP spawn (`AGENT_SPAWN_MCP=true`); CORS env pattern shared with the other apps.
  - Agent Console UI (`/procurementops/agent`, `AgentConsole.tsx`): task input + suggested tasks (ops check / restock / governed PO commit / sourcing), live trace with BLOCKED·403 badges and error details, agent report panel; cross-linked from Command Center top bar (primary CTA), Governance Console, and Operations Console.
  - 4th Cloud Run service `procurement-agent` → https://procurement-agent-159833773363.asia-south1.run.app (Vertex Gemini, in-container MCP → deployed ProcurementOps, timeout 600s); console rebuilt with `NEXT_PUBLIC_AGENT_API_BASE_URL`.
- Verified: ProcurementOps suite 176 (13 new agent-service tests), backend 211, frontend 21 (+2 AgentConsole) + tsc + build, boundary green. Live local + cloud: agent ran "commit a governed PO for PREQ-002" — trace shows `attempt_create_purchase_order` → **BLOCKED · 403 forbidden_role (segregation of duties)** → case-story/readiness inspection → `orchestrate_remediation` → governed submit + approve, with an accurate agent report. Deployed console ran a cloud agent task end-to-end (2 tool calls, 10.5s).

## Active Phase

Phase 37 - Agent Console (completed 2026-06-11)

## Next Phase

Demo video (≤3 min, lead with the Agent Console) + Devpost submission write-up — due Thu 2026-06-11, 2:00pm PDT.
