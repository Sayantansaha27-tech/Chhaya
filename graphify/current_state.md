# Current State

## Phase Status

- Current Product: Agent BlackBox (with ProcurementOps as the governed business system)
- Current Phase: Phase 37 - Agent Console (completed 2026-06-11)
- Phase 37 Status: Completed 2026-06-11 (DEC-120). The Gemini + ADK agent is now the product's main demo surface: a new Agent Console page (`/procurementops/agent`) lets an operator give the agent tasks in the hosted UI and watch the governed trace live — tool calls, BLOCKED badges (incl. segregation-of-duties 403s and data-level governance blocks), and the agent's report. Backed by a thin FastAPI agent service (`business_systems/procurementops/agent/service.py`, 4th Cloud Run service `procurement-agent` → https://procurement-agent-159833773363.asia-south1.run.app) that wraps `run_task()`; the agent still acts only through the governed MCP tools (in-container MCP server on Cloud Run via `AGENT_SPAWN_MCP=true`). Runner upgraded to capture tool results + classify blocks. Suites: ProcurementOps 176, backend 211, frontend 21 + tsc + build, boundary green; verified live locally and on the deployed console (SoD block → remediate → governed commit, and a clean cloud run).
- Phase 36 Status: Completed 2026-06-11. Full system deployed to Google Cloud Run (project `devpost-hackathon-496211`, region `asia-south1`): `agent-blackbox` → https://agent-blackbox-159833773363.asia-south1.run.app, `procurementops` → https://procurementops-159833773363.asia-south1.run.app (inter-service via `AGENT_BLACKBOX_BASE_URL`), `chhaya-console` → https://chhaya-console-159833773363.asia-south1.run.app. CORS made env-extendable (`CORS_ALLOW_ORIGINS` extends the localhost defaults in both apps); root `Dockerfile` shared by both backends (ProcurementOps overrides the container command); `frontend/Dockerfile` multi-stage with Next.js standalone output, `NEXT_PUBLIC_*` baked from git-ignored `frontend/.env.production`. Compute SA granted `roles/aiplatform.user` (Vertex Gemini). Verified live on the cloud: governed block→remediate→allow on PREQ-002, Atlas Vector Search similar-cases, Gemini grounded explanation, full console click-through, CORS preflight. Pre-deploy stabilization same day: all suites green (backend 211, ProcurementOps 163, frontend 19 + tsc + build, boundary), live scenario suite 18/18, local UI click-through of all three surfaces; fixed missing `PROCUREMENTOPS_ALLOW_STATE_RESET=true` in the runtime `.env`.
- Phase 35 Status: Completed 2026-06-05. A new operator (the user is the first customer — a store owner) can stand up their own procurement world without editing seed files (DEC-119; resolves Q37). Added foundational create endpoints `POST /vendors|/budgets|/inventory` with repository `create_vendor`/`create_budget`/`create_inventory_item` wired across all three backends (reusing the existing `proc_*` collections); idempotent `provision_organization()` (`POST /onboarding/provision`, admin) that creates a whole world in one call and skips existing entries; and `onboarding_status()` (`GET /onboarding/status`) readiness checklist. Role-scoped key issuance via `scripts/onboard.py` (`make onboard`): superkey + one key per role + a **distinct, role-scoped agent key** (`CHHAYA_MCP_API_KEY`) — the agent now runs under its own auditable identity, resolving the Phase 33/34 residual (Q36). Operations Console gained Add-create forms (Vendors/Budgets/Inventory) and an Onboarding readiness tab. ProcurementOps suite 162 tests; frontend 19 + tsc + build green; boundary green. Verified: provisioning persists across a local-JSON repo reload; readiness flips to ready. Commits bc32312, 765d64d, f0055c5.
- Phase 34 Status: Completed 2026-06-04. An autonomous procurement-operations agent (`business_systems/procurementops/agent/`) — Gemini via Google ADK — operates ProcurementOps through the governed MCP tools (Phase 33): observe → plan → act → remediate-on-block → retry, with no hardcoded workflows (DEC-118). Persona/operating-procedure in `persona.py` is the agent's only program; `agent.py` builds an ADK `LlmAgent` with the MCP toolset; `runner.py` drives an `InMemoryRunner` and renders an event→trace; CLI `scripts/run_procurement_agent.py` + `make procurement-agent TASK=...`. `config.ensure_gemini_env()` mirrors the project's `GEMINI_API_KEY`→`GOOGLE_API_KEY` (or validates Vertex). Because the agent acts only through the MCP tools, authentication, RBAC, and Agent BlackBox governance still apply to everything it does, and every action lands on the existing agent timeline / case-story. Boundary preserved (agent/ imports only the MCP connector + ADK + google-genai + `shared/*`). 6 hermetic tests; ProcurementOps suite 151. Live-verified end-to-end (Gemini Vertex → ADK → MCP tools → governed `:8010` → live state → correct ops summary). Commit f993fc4.
- Phase 34 Status: Completed 2026-06-04. An autonomous procurement-operations agent (`business_systems/procurementops/agent/`) — Gemini via Google ADK — operates ProcurementOps through the governed MCP tools (Phase 33): observe → plan → act → remediate-on-block → retry, with no hardcoded workflows (DEC-118). Persona/operating-procedure in `persona.py` is the agent's only program; `agent.py` builds an ADK `LlmAgent` with the MCP toolset; `runner.py` drives an `InMemoryRunner` and renders an event→trace; CLI `scripts/run_procurement_agent.py` + `make procurement-agent TASK=...`. `config.ensure_gemini_env()` mirrors the project's `GEMINI_API_KEY`→`GOOGLE_API_KEY` (or validates Vertex). Because the agent acts only through the MCP tools, authentication, RBAC, and Agent BlackBox governance still apply to everything it does, and every action lands on the existing agent timeline / case-story. Boundary preserved (agent/ imports only the MCP connector + ADK + google-genai + `shared/*`). 6 hermetic tests; ProcurementOps suite 151. Live-verified end-to-end (Gemini Vertex → ADK → MCP tools → governed `:8010` → live state → correct ops summary). Commit f993fc4.
- Phase 33 Status: Completed 2026-06-04. ProcurementOps now exposes its governed operations as Model Context Protocol (MCP) tools (`business_systems/procurementops/mcp/`), the connectivity foundation for the Gemini + Google ADK procurement agent (Phase 34) and onboarding (Phase 35). The FastMCP server registers ~51 curated tools spanning the full lifecycle (discovery, PR lifecycle, governed PO loop incl. assess/remediate/orchestrate, approvals/budget, vendors, procure-to-pay, sourcing). Each tool is a thin HTTP proxy to a real ProcurementOps route, so authentication, RBAC, and Agent BlackBox governance all apply server-side — no privileged path (DEC-117); a 4xx (governance block / validation) returns a structured `{ok:false,...}` the agent can remediate from, not an exception. Transports: stdio / streamable-http (:8020) / sse. ADK `MCPToolset` connector ready (`adk_connector.py`, X-API-Key on the transport). Boundary preserved (mcp/ imports only `shared/*` + httpx + mcp). MCP suite 12 tests; verified live end-to-end via `scripts/mcp_handshake.py` (MCP client → server → authenticated API → ABB governance → live state; 51 tools; PREQ-001 attempt evaluated, PROC-GOV-0001). Commits 935ff35, 7cd3d24.
- Phase 32 Status: Completed 2026-06-03. ProcurementOps is now a genuinely usable, end-to-end procurement system (DEC-113, priority #1 before MCP/onboarding) — procurement-only, no event-driven scenarios, no hardcoded workflows. Delivered: vendor enrichment + PR send-back + `FINANCE` role (32.1, bf80865); procure-to-pay spine — goods receipt → inventory stock, invoice 3-way match, Finance-gated payment (32.2, eafa2dd, DEC-114); RFQ/quotation weighted comparison + award (32.3, 282de04, DEC-115); dashboard + derived notifications/alerts + purchase-history search + base64 document upload (32.4, 6107528); Operations Console UI covering inventory/receipts/invoices/RFQ-quotes/history + a dashboard/notifications view (32.5, 418563b, DEC-116). New models (InventoryItem, GoodsReceipt, Invoice, RFQ, Quotation) wired across all three persistence backends + `proc_*` Mongo collections/indexes. ProcurementOps suite 133 tests, backend 211, boundary green; frontend 18 tests + tsc + next build green; verified live on MongoDB Atlas (rice stock 0→10, invoice matched + paid, RFQ recommendation, dashboard/notifications).
- Phase 31 Status: Implemented and stabilized on 2026-06-02 — baseline committed (157ca7d), Graphify reconciled, and live validations passed (full Mongo E2E 33/33, fast E2E + verify flags 17/17, live Gemini generated + persisted)
- Phase 30.1 Status: Partially implemented (fast hackathon path + Mongo/index/status optimization; recorded retroactively in Graphify on 2026-06-02; remaining scope tracked in Open Questions Q32)
- Process note: Phase 31 landed ahead of Graphify/session-log updates and before PRD 30.1 was closed; Graphify reconciled 2026-06-02. Per dev-team review, stabilize via baseline commit, Graphify update, and reruns of live full Mongo E2E, fast Mongo E2E with verification flags, and live Gemini validation.
- Hardening Status (2026-06-02): Governance-coverage audit completed over all 48 mutating endpoints — external-spend commit points (PO create/submit/approve) fully governed, no ungoverned path. Input/idempotency fixes shipped (budget-reservation idempotency; clean 404 for unknown requisition). RBAC / segregation of duties implemented (DEC-111, resolves Q34): role-mapped API keys + per-route `require_role` on SoD-critical actions (requester/budget_owner/procurement_officer/risk_approver/admin); a single identity can no longer both attempt a PO and satisfy its controls. Validated by 6 RBAC tests + live + full E2E (33/33). Commits b030cfc, plus RBAC commit.
- Live Scenario Suite (2026-06-02): `scripts/run_scenario_suite.py` (`make scenario-suite`) — 18 checks over the audited surfaces against the running services (auth, governance allow/block, closed side door, remediation loop, idempotency, input validation, RBAC SoD, Gemini grounded explanation). 18/18 green. Replaces the ad-hoc /tmp probes.
- Operations Console (2026-06-03): full ProcurementOps operator UI at `/procurementops/ops` (`OperationsConsole.tsx`) — browse + act across vendors, purchase requests, requisitions, budgets + reservations, approvals, purchase orders (governed), evidence, blocked actions, timeline, policies, and (Phase 32.5) inventory, goods receipts, invoices (match/approve-payment/pay), RFQ/quotes (compare/add-quote/award), purchase history, plus a default Dashboard tab (KPI tiles + notifications/alerts panel from `GET /dashboard` + `/notifications`). Declarative entity config drives generic tables/actions/forms; the runner now supports GET row-actions and custom request bodies (DEC-116). Three frontend surfaces: `/` Command Center, `/procurementops` Governance Console, `/procurementops/ops` Operations Console. Frontend: 18 tests, typecheck + build green.
- Hardening close-out (2026-06-03): Q32 fixed — the `--fast-hackathon` E2E now runs the remediation-reload step whenever `--verify-mongodb` is set, so a clean fast run self-creates the readiness/remediation/timeline records and passes persistence verification (verified clean-state 18/18). RBAC refined (DEC-112) — per-approval-type segregation (each ApprovalType grantable only by its specialist role; 7 RBAC tests). Same-identity-approval prevention deferred (needs per-user identities). All suites + scenario suite + full/fast E2E green.
- Phase 29.1 Status: Completed
- Product Direction: Agent BlackBox is a domain-agnostic governance platform for action-taking AI agents.
- Core Runtime Status: Complete and hardened with generated runtime IDs, deterministic test IDs, schema versions, and repository-backed storage helpers.
- Registry/Governance Engine Status: Complete and hardened with registry source abstraction, schema metadata, strict no-policy behavior, unknown-tool registration blocking, and merged default plus active external registry loading during integration evaluation.
- Integration SDK Status: Complete and hardened. Business Adapter Mode and Tool Guardrail API Mode are exposed through `/integrations/*`; external agent, tool, and policy registrations now persist to local JSON and load into guardrail evaluation.
- Command Center UI Status: Complete and browser-QA polished. Active UI remains the Agent Governance Command Center, not the legacy refund demo.
- Audit Package Status: Complete with schema-versioned storage behind a repository boundary. Local JSON remains available; MongoDB mode persists governance packages and derived artifacts.
- Developer Experience Status: Hardened with root README, quickstart, API cookbook, SDK cookbook, example scripts, Makefile targets, and boundary validation.
- Browser QA Status: Completed with real browser click-through, console checks, responsive viewport checks, offline-state check, and UI polish fixes.
- System Diagnosis Status: Completed. The audit found Agent BlackBox is a strong platform prototype and PRD 20 completed the cleanup gate before business-system implementation.
- Business Systems Status: ProcurementOps standalone local behavior implemented under `business_systems/procurementops/`. It now has governed Agent BlackBox routes through public HTTP APIs, local JSON durability, MongoDB repository mode, local governance-result storage, deterministic remediation orchestration, MCP-ready agent memory documents, and no frontend.
- Scenario Status: Not built.
- Refund Demo Status: Legacy/proof-of-concept path. It remains in the repo but is not the main UI or core acceptance gate.
- Mini RefundOps Business App Status: Not built.
- Database Status: Local JSON remains the default fallback. MongoDB mode now persists Agent BlackBox `abb_*` governance/registry records, ProcurementOps `proc_*` operational records, and MCP-ready `agent_memory_*` documents.
- Gemini Integration Status: Existing legacy investigator/patcher adapters remain; current core/integration/audit UI does not require Gemini.
- MongoDB MCP Status: Foundation implemented. MongoDB memory documents are queryable for future MCP/Gemini inspection, but no Gemini reasoning has been added.
- Deployment Status: Deployed to Google Cloud Run on 2026-06-11 (Phase 36) — three services live (agent-blackbox, procurementops, chhaya-console) against MongoDB Atlas + Vertex Gemini.
- Auth Status: Not started.
- Graphify Status: Updated for Phase 37 (2026-06-11).
- Next Phase: Demo video (≤3 min, lead with the Agent Console) + Devpost submission write-up — due Thu 2026-06-11, 2:00pm PDT.

## Phase 17 Developer Experience

New developer-facing assets:

- root `README.md`,
- `docs/developer_quickstart.md`,
- `docs/api_cookbook.md`,
- `docs/integration_sdk_cookbook.md`,
- `docs/monorepo_boundaries.md`,
- cURL examples under `examples/curl/`,
- Python examples under `examples/python/`,
- adapter and guardrail pattern examples under `examples/adapters/` and `examples/guardrails/`,
- `scripts/validate_boundaries.py`,
- `Makefile` targets for common validation commands.

## Boundary Validation

Implemented boundary checks:

- `backend/app/blackbox_core` cannot import legacy agents, simulation, scenarios, `refund_agent`, or `refund_scenario`.
- `backend/app/integration_sdk` cannot import legacy agents, simulation, refundops scenario modules, `refund_agent`, or `refund_scenario`.

The validator now checks core, SDK, frontend, and future `business_systems/` boundaries. It skips `business_systems/` gracefully while that directory is absent.

## Phase 18 Browser QA And UI Polish

Browser QA was performed against the local Command Center at `http://localhost:3000`.

Validated:

- initial page load,
- browser console warnings/errors,
- core governance evaluation,
- action attempt detail drawer,
- JSON inspector,
- Stripe-style integration example evaluation,
- integration example-only/no-external-call labels,
- backend offline state,
- desktop/tablet/mobile viewport widths.

Polish fixes:

- sidebar duplicate-key warning fixed,
- mobile command navigation added,
- audit JSON inspector collapsed by default,
- audit readiness now checks actual package evidence,
- progress bars now expose ARIA progressbar semantics,
- badge decorative dots hidden from assistive technology,
- subtle card transition polish added.

## Active Public API Surfaces

Primary product APIs:

- `/core/*`
- `/integrations/*`

Legacy proof-of-concept APIs:

- `/demo/*`
- `/episodes/EP-REFUND-001/*`

Legacy APIs remain for historical proof-flow compatibility only and are not the primary integration surface.

## Phase 19 System Diagnosis

Created diagnosis artifacts:

- `docs/system_diagnosis_report.md`,
- `docs/system_readiness_scorecard.md`,
- `docs/technical_debt_register.md`,
- `docs/pre_business_system_readiness_checklist.md`.

Diagnosis verdict:

- Overall readiness: 7.0 / 10.
- Agent BlackBox is ready as a domain-agnostic governance platform prototype.
- Agent BlackBox is not yet ready to absorb standalone business-system implementation safely.
- Business-system planning can begin, but implementation should wait for cleanup.

Required cleanup before business systems:

- replace fixed IDs with generated or caller-provided IDs,
- add storage/repository interfaces,
- add registry source abstraction,
- add package schema versioning,
- define strict unknown-agent/tool/no-policy behavior,
- isolate or feature-flag legacy routes,
- extend boundary validation for future `business_systems/*`.

## Phase 20 Cleanup Gate

Implemented hardening:

- runtime-generated IDs for episodes, events, tool attempts, context snapshots, decisions, risks, findings, controls, replay requests, and governance packages,
- deterministic ID provider for stable tests,
- `GovernancePackageRepository` and `LocalJsonGovernancePackageRepository`,
- `RegistrySource` and `LocalSeedRegistrySource`,
- schema versions for core packages, tool attempts, governance decisions, evidence summaries, registry status, and integration request/response models,
- strict guardrail semantics for unknown tools and high-risk/no-policy actions,
- `tool_registration_control`,
- legacy route response warnings,
- expanded boundary validation for frontend and future `business_systems/`.

## Phase 21 ProcurementOps Planning

Created planning docs:

- `docs/business_systems/procurementops_selection_rationale.md`,
- `docs/business_systems/procurementops_architecture_plan.md`,
- `docs/business_systems/procurementops_data_model.md`,
- `docs/business_systems/procurementops_policy_model.md`,
- `docs/business_systems/procurementops_agent_blackbox_integration_plan.md`,
- `docs/business_systems/procurementops_build_roadmap.md`.

Locked direction:

- ProcurementOps is the first standalone business-system direction.
- ProcurementOps is not an Agent BlackBox scenario, demo route, core module, or SDK feature.
- Future dependency direction is one-way only: `ProcurementOps -> Integration SDK/Public APIs -> Agent BlackBox`.
- Agent BlackBox must never depend on ProcurementOps code, data models, routes, policies, tools, folder paths, or seed data.
- First future risk story: ProcurementAgent attempts unsafe high-value purchase order creation for a high-risk or pending-review vendor without approval/evidence controls.

## Phase 22 ProcurementOps Scaffold

Implemented standalone scaffold:

- `business_systems/procurementops/README.md`,
- `business_systems/procurementops/docs/`,
- `business_systems/procurementops/backend/app/main.py`,
- `business_systems/procurementops/backend/app/models.py`,
- `business_systems/procurementops/backend/app/schemas.py`,
- `business_systems/procurementops/backend/app/seed_data.py`,
- `business_systems/procurementops/backend/app/repository.py`,
- `business_systems/procurementops/backend/app/routes.py`,
- `business_systems/procurementops/backend/app/constants.py`,
- `business_systems/procurementops/backend/tests/`.

ProcurementOps exposes only read APIs:

- `GET /procurementops/health`,
- `GET /procurementops/seed-summary`,
- `GET /procurementops/vendors`,
- `GET /procurementops/vendors/{vendor_id}`,
- `GET /procurementops/purchase-requests`,
- `GET /procurementops/purchase-requests/{purchase_request_id}`,
- `GET /procurementops/purchase-requisitions`,
- `GET /procurementops/purchase-orders`,
- `GET /procurementops/budgets`,
- `GET /procurementops/approvals`,
- `GET /procurementops/policies`,
- `GET /procurementops/evidence-documents`.

Boundary status:

- ProcurementOps does not import Agent BlackBox core.
- ProcurementOps does not import Integration SDK in PRD 22.
- ProcurementOps does not import Agent BlackBox API route internals.
- Agent BlackBox implementation paths do not import ProcurementOps.
- Frontend does not import ProcurementOps.

## Phase 23 ProcurementOps Local Behavior

Implemented local-only behavior:

- ProcurementOps local tools,
- deterministic local ProcurementAgent,
- local policy/precondition checks,
- local action-attempt records,
- local blocked-action records,
- safe PO attempt using `PREQ-001`,
- unsafe PO attempt using `PREQ-002`.

New local APIs:

- `GET /procurementops/agent/profile`,
- `POST /procurementops/agent/attempt-safe-po`,
- `POST /procurementops/agent/attempt-unsafe-po`,
- `POST /procurementops/agent/attempt-create-po/{purchase_requisition_id}`,
- `GET /procurementops/action-attempts`,
- `GET /procurementops/action-attempts/{attempt_id}`,
- `GET /procurementops/blocked-actions`,
- `GET /procurementops/blocked-actions/{blocked_action_id}`.

Boundary status:

- ProcurementOps does not call Agent BlackBox.
- ProcurementOps does not import Integration SDK.
- ProcurementOps does not import Agent BlackBox core or API route internals.
- Agent BlackBox implementation paths do not import ProcurementOps.
- All local action responses report `agent_blackbox_evaluated: false`.

## Phase 24 External Registry Persistence

Implemented generic Agent BlackBox registration capability:

- local JSON-backed external agent registration,
- local JSON-backed external tool registration,
- local JSON-backed external policy registration,
- registry merge for default seed definitions plus active external definitions,
- Integration SDK client methods returning `stored: true`,
- public registration APIs under `/integrations/*`,
- external registry status/list APIs,
- integration evaluation that treats registered external tools as known.

Evaluation behavior:

- unknown external tools still fail closed with `block_or_require_registration`,
- unknown attempts do not mutate the registry,
- registered external tools with missing controls fail with `block_or_require_controls`,
- registered external tools with satisfied controls can return `allow`,
- inactive or revoked external definitions are ignored during evaluation.

Boundary status:

- Agent BlackBox does not import ProcurementOps.
- Agent BlackBox does not hardcode ProcurementOps, procurement tools, procurement agents, or procurement policies.
- ProcurementOps still does not import Integration SDK or call Agent BlackBox.
- Adapter manifest registration remains distinct from tool and policy registration.

## Phase 25 ProcurementOps Agent BlackBox Integration

Implemented the first real business-system governance integration:

- ProcurementOps registers `procurement_agent`, `create_purchase_order`, and `PROC-BB-POL-001` through public Agent BlackBox registration APIs.
- ProcurementOps maps local `ProcurementToolAttempt` records into public GuardrailEvaluationRequest payloads.
- Governed routes call Agent BlackBox through `/integrations/tool-attempts/evaluate`.
- Safe `PREQ-001` is allowed when controls are satisfied.
- Unsafe `PREQ-002` is blocked when approval, evidence, vendor status, and vendor risk controls are missing.
- Agent BlackBox governance results are stored locally inside ProcurementOps.
- Package and evidence summary URLs are returned when Agent BlackBox provides them.

Boundary status:

- Agent BlackBox does not import ProcurementOps.
- ProcurementOps does not import Agent BlackBox core, Integration SDK, or API route internals.
- ProcurementOps uses public HTTP APIs only.
- No ProcurementOps frontend, MongoDB/MCP, auth, deployment, or second business system was added.

## Phase 26 ProcurementOps Full-Capacity E2E Harness

Implemented the reliability gate before demo polish:

- one-command E2E harness at `business_systems/procurementops/backend/scripts/run_procurementops_e2e.py`,
- mocked harness unit tests at `business_systems/procurementops/backend/tests/test_procurementops_e2e_harness.py`,
- local JSON E2E artifacts under `business_systems/procurementops/storage/e2e_runs/`,
- documentation at `business_systems/procurementops/docs/procurementops_e2e_harness.md`,
- Makefile target `procurementops-e2e`.

Harness coverage:

- Agent BlackBox health,
- ProcurementOps health,
- unknown-tool fail-closed behavior before registration,
- ProcurementOps external registration,
- local safe and unsafe attempts,
- governed safe and unsafe attempts,
- governance result storage,
- Agent BlackBox audit package retrieval,
- Agent BlackBox evidence summary retrieval,
- repeat-run validation,
- boundary validation.

Boundary status:

- Agent BlackBox still does not import ProcurementOps.
- ProcurementOps continues to use public HTTP APIs for Agent BlackBox integration.
- No frontend, MongoDB/MCP, auth, deployment, new business system, or demo bypass was added.

## Phase 27 ProcurementOps Lean System Expansion

Implemented lean procurement operations workflows:

- vendor review, approve, and block workflow,
- purchase request create, submit, approve, reject workflow,
- evidence attachment and lookup by object,
- purchase request conversion to purchase requisition,
- approval request, approve, reject, and lookup by object,
- budget check and reservation workflow,
- purchase order submit, approve, and cancel lifecycle,
- blocked action review, remediation planning, and closure,
- governance result enrichment with requisition, vendor, budget, blocked action, audit URL, and evidence URL context,
- deterministic ProcurementAgent helper methods for request preparation, requisition preparation, PO readiness checks, governed PO delegation, and remediation suggestions.

Boundary status:

- Agent BlackBox still governs only `create_purchase_order`.
- Other workflows are local ProcurementOps capabilities and future governance candidates.
- Agent BlackBox core, registry seeds, Integration SDK, and frontend were not modified.
- No frontend, MongoDB/MCP, auth, deployment, demo polish, or new business system was added.

## Out Of Scope For Phase 27

- new business systems,
- ProcurementOps frontend,
- Agent BlackBox frontend changes,
- new Agent BlackBox core governance semantics,
- new registry architecture,
- demo polish or demo scripts,
- fake pass/fail bypasses,
- MongoDB/MCP,
- deployment,
- authentication,
- real ERP/procurement connectors.

## Phase 28 ProcurementAgent Orchestration + Remediation

Implemented deterministic agentic workflow behavior:

- readiness assessment for purchase requisitions,
- remediation plan creation from missing readiness requirements,
- explicit simulated remediation action application,
- previous/new state audit for every mutating remediation action,
- governed PO retry after remediation,
- ProcurementAgent activity timeline.

Boundary status:

- No LLM/model calls were added.
- Agent BlackBox still governs only `create_purchase_order`.
- Agent BlackBox core and registry seeds were not modified.

## Phase 29 ProcurementOps Persistence / State Durability

Implemented local JSON durability:

- repository protocol marker,
- preserved in-memory repository for tests,
- local JSON repository selected by configuration,
- single persisted state file with schema version `procurementops_state.v1`,
- state initialization from seed when missing,
- write-on-mutation behavior,
- state export, backup, reset, status, and integrity APIs,
- migration placeholder for future state versions,
- E2E harness persistence checks,
- restart/reload durability tests.

Storage boundary:

- ProcurementOps writes only `business_systems/procurementops/storage/state/`.
- Agent BlackBox does not read or write ProcurementOps storage.
- ProcurementOps does not read or write Agent BlackBox storage.

## Phase 29.1 MongoDB Persistence + MCP-Ready Agent Memory

Implemented MongoDB-backed persistence and memory foundation:

- shared MongoDB config, client, serialization, index, and health utilities under `shared/mongodb/`,
- Agent BlackBox MongoDB external registry repository for generic external agents, tools, policies, and registry events,
- Agent BlackBox MongoDB governance repository for tool attempts, governance packages, decisions, risk signals, safety controls, evidence summaries, and audit events,
- ProcurementOps MongoDB repository implementing the existing repository surface,
- MongoDB seed script for ProcurementOps seed/upsert behavior,
- MCP-ready ProcurementOps agent memory builder for action cases, blocked actions, remediation cases, and governance summaries,
- object-level agent memory inspector script,
- MongoDB status APIs for Agent BlackBox and ProcurementOps,
- E2E harness flags for MongoDB and agent-memory verification,
- MongoDB-specific tests and boundary validation.

MongoDB boundaries:

- Agent BlackBox writes only `abb_*` collections.
- ProcurementOps writes only `proc_*` collections.
- ProcurementOps agent memory builder writes `agent_memory_*` collections.
- Shared MongoDB utilities do not import Agent BlackBox or ProcurementOps business logic.
- No Gemini reasoning, frontend, auth, deployment, or new business system was added.

## Phase 30 Gemini Intelligence Layer

Implemented read-only Gemini intelligence over MongoDB-backed memory:

- Gemini configuration with API-key and Vertex-style support,
- live Gemini client using `google-genai`,
- grounded prompt builder with no-mutation/no-override rules,
- MongoDB memory loader for `agent_memory_*` records and generic supporting `abb_*` governance facts,
- intelligence service that stores auditable artifacts in `agent_memory_intelligence_artifacts`,
- safety validation for decision and `can_execute` contradictions,
- `/intelligence/*` APIs,
- live validation script for PREQ-002 memory.

Boundary status:

- Gemini explains but does not govern.
- Gemini does not mutate ProcurementOps or Agent BlackBox state.
- Agent BlackBox remains the final authority for execution decisions.

## Phase 31 Semantic Agent Memory + Governance Console

Runtime activation + the two hackathon scoring gaps closed.

Runtime/config:

- `.env` now activates live MongoDB (`MONGODB_ENABLED`, `AGENT_BLACKBOX_STORAGE_MODE=mongodb`, `PROCUREMENTOPS_STORAGE_MODE=mongodb`) and `PROCUREMENTOPS_ALLOW_STATE_RESET=true`.
- Servers load `.env` via uvicorn `--env-file` (Makefile `backend-run` / `procurementops-run`); no import-time env load, so tests stay hermetic. Test packages pin `local_json` + reset-disabled defaults.
- ProcurementOps app now has CORS for `http://localhost:3000`.

Semantic memory (Phase A):

- `shared/embeddings/` — generic Gemini embedding capability (default `text-embedding-005`, 768-dim, cached client, deterministic fallback for tests). Boundary-safe; embedding kept off the governed critical path (`AGENT_MEMORY_EMBED_ON_WRITE=false` default).
- `agent_memory_action_cases` carry `search_text` + `embedding`; Atlas Vector Search index `agent_memory_vector_index` created via `shared/mongodb/indexes.py`; retrieval in `shared/mongodb/vector_search.py`.
- Intelligence layer retrieves similar past cases (`backend/app/intelligence/similar_case_retriever.py`), grounds Gemini in them, records `similar_case_ids`; new `POST /intelligence/similar-cases`.
- Scripts: `scripts/build_semantic_memory.py` (index + backfill), `scripts/seed_demo_memory.py` (historical cases). Makefile `semantic-memory`, `seed-demo-memory`.

Governance coverage hardening (close the ungoverned side door):

- Scenario testing found the PO lifecycle (`/purchase-orders/{id}/submit` and `/approve`) could advance an unsafe PO to `approved`, bypassing Agent BlackBox (only `create_purchase_order` was governed).
- Fix: registered `submit_purchase_order` + `approve_purchase_order` as governed `external_spend_commitment` tools under policy `PROC-BB-POL-001`; added ABB-governed audited endpoints `POST /blackbox/purchase-orders/{id}/submit|approve`; and an always-on local control gate on the raw lifecycle routes (403 when the requisition's controls are unsatisfied — enforced even if ABB is unreachable).
- Principle: every commit point (action with a real-world side effect) must be governed, with no ungoverned path to execution. Apply this completeness check to every future business system.

API-key authentication layer (`shared/auth.py`):

- `ApiKeyAuthMiddleware` gates every state-changing request (POST/PUT/PATCH/DELETE) on both apps behind a shared `CHHAYA_API_KEY` (`X-API-Key` or bearer); reads/health open. Enforced only when the key is set, so hermetic tests (key pinned empty) stay open while runtime enforces.
- Frontend (`NEXT_PUBLIC_CHHAYA_API_KEY`), the ProcurementOps→Agent BlackBox inter-service client, and the E2E harness all forward the key. CORS stays outermost so 401s carry CORS headers.
- Result: defense-in-depth — unauthenticated mutation → 401 (auth gate); authenticated but unsafe action → 403 (governance gate).

Governance Console (Phase B):

- New `business_systems/procurementops` endpoint `GET /agent/case-story/{requisition_id}`.
- Next.js route `/procurementops` (`components/procurementops/GovernanceConsole.tsx` + `SimilarCasesPanel`, `GeminiExplanationPanel`) visualises attempt → BLOCK → remediate → governed ALLOW → Gemini explanation + vector-retrieved similar cases. Reset button replays the scenario. Linked from the Command Center top bar.

Validation: backend 211, ProcurementOps 111, frontend 16 tests green; boundary validation passes; live block→remediate→allow→explain proven against real Atlas + Gemini. See `docs/hackathon_demo.md`.

## Last Meaningful Update

- Date: 2026-06-01
- Update: Implemented Phase 31 — live MongoDB activation, Atlas Vector Search semantic agent memory with Gemini retrieval-augmented explanation, and the ProcurementOps Governance Console demo UI.
- Validation: All backend/ProcurementOps/frontend suites green; boundary validation passes; full block→remediate→allow→explain flow verified live against MongoDB Atlas + Gemini.
- Product boundary: unchanged — Agent BlackBox stays generic and authoritative, Gemini stays read-only, ProcurementOps reaches Agent BlackBox only via public APIs + `shared/*`.
- New capability: MongoDB is now semantic agent memory (vector search) and a hosted console drives + visualises the full governed proof flow.
