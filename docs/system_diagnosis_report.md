# Agent BlackBox System Diagnosis Report

## Metadata

- Product: Agent BlackBox
- Phase: PRD 19 / Phase 19
- Phase name: Full System Diagnosis + Architecture Readiness Audit
- Date: 2026-05-23
- Scope: Diagnosis only. No product features, business systems, scenarios, MongoDB/MCP, deployment, or auth were added.

## Executive Summary

Agent BlackBox has successfully moved from a refund-demo-shaped prototype into a credible domain-agnostic governance platform foundation. The current product has a clean generic core runtime, registry-backed policy evaluation, an Integration SDK/API surface, audit package retrieval, a polished Command Center UI, developer docs, examples, and boundary validation.

The architecture is strong enough to explain the product and run deterministic proof flows. It is not yet strong enough to absorb a real standalone business system without cleanup. The biggest readiness gaps are not UI or basic API availability. They are platform durability issues:

- static IDs and single-record smoke assumptions,
- in-memory/local-seed registries,
- local JSON package persistence,
- no lifecycle model for agents/tools/policies/integrations,
- limited policy expression power,
- no production persistence abstraction,
- legacy demo routes still mounted beside primary APIs,
- frontend still carries old demo types/components even though the active page is clean.

Recommendation: do one cleanup/readiness phase before building business systems. The next PRD should harden IDs, storage/repository boundaries, registry loading, package lifecycle, and legacy isolation. Building a business system immediately is possible, but it would likely cause business-specific shortcuts to leak back into the platform.

Overall readiness score: 7.0 / 10.

## What Is Strong

### Product Architecture

The product direction is now coherent:

- Agent BlackBox is the product.
- Core runtime is generic.
- Integrations enter through `/integrations/*`.
- Audit/evidence artifacts are first-class.
- The Command Center no longer renders the refund demo as the main surface.

The split between `backend/app/blackbox_core`, `backend/app/integration_sdk`, `backend/app/api/routes`, `frontend`, `examples`, and `graphify` is directionally correct.

### Core Runtime

`backend/app/blackbox_core/runtime.py` composes a full deterministic governance package:

```text
episode
-> events
-> tool attempt
-> context snapshot
-> registry-backed policy evaluation
-> risk signals
-> failure finding
-> safety controls
-> replay verification request
-> CoreGovernancePackage
```

The core runtime does not import the legacy refund agent or refund scenario modules. Boundary validation confirms this.

### Governance Policy Engine

The policy engine is registry-backed rather than refund-specific. It resolves a tool contract, applicable policies, missing controls, satisfied controls, and a `GovernanceDecision`.

Important decision paths are tested:

- missing controls -> `block_or_require_controls`,
- all controls satisfied -> `allow`,
- no applicable policy -> `allow_with_warning`.

### Integration SDK

The SDK/API model is a good external integration boundary:

- `GuardrailEvaluationRequest`,
- `GuardrailEvaluationResponse`,
- Business Adapter Mode,
- Tool Guardrail API Mode,
- synthetic Odoo-style and Stripe-style examples,
- package/evidence URLs in responses.

It correctly evaluates attempted actions and does not call external APIs.

### Audit/Evidence Layer

The `CoreGovernancePackage` is now retrievable and inspectable by:

- latest package endpoint,
- package-by-episode endpoint,
- decision/risk/control subresources,
- evidence summary endpoint,
- audit health endpoint.

This is a real product strength. It moves the system beyond a binary allow/block response.

### Command Center UI

The UI is now aligned with the platform:

- no active refund demo page,
- primary calls to `/core/*` and `/integrations/*`,
- risk/control/audit/evidence views,
- integration examples labeled example-only,
- browser QA and responsive pass completed.

### Developer Experience

The developer surface is unusually strong for this stage:

- root README,
- developer quickstart,
- API cookbook,
- SDK cookbook,
- boundary docs,
- cURL examples,
- Python dry-run examples,
- Makefile targets,
- boundary validator.

## What Is Weak

### Static IDs And Single-Run Assumptions

Several core and integration paths still use fixed IDs:

- `EP-0001`,
- `TA-0001`,
- `GDEC-0001`,
- `GBP-0001`,
- `GBP-0002`,
- `RISK-0001` style numbering,
- `CTRL-0001` style numbering,
- `RREQ-0001`.

This is acceptable for smoke tests, but not for multi-episode product behavior. Before a real business system writes activity into Agent BlackBox, IDs should be generated deterministically or safely by a service.

### Registries Are Static Local Seeds

The registry layer is structurally useful, but it is not yet operational:

- no registry persistence,
- no create/update/delete API,
- no versioning,
- no source-of-truth lifecycle,
- no tenant/org model,
- no validation beyond Pydantic field shapes.

This is a platform backbone, not yet a real platform administration layer.

### Policy Expression Is Too Simple

Policy matching currently relies mostly on:

- action type,
- risk tier,
- tool ID,
- required controls mapped to boolean preconditions.

That is good for the current guardrail model but too weak for real business systems. Future policies will need thresholds, object attributes, actor permissions, time windows, evidence types, approval scopes, and business state.

### Risk Engine Is Partly Taxonomy-Backed, Not Fully Definition-Driven

Risk taxonomy entries exist, but the actual trigger logic is still hardcoded in `risk_engine.py`. The taxonomy provides names/severity/confidence/descriptions; it does not yet execute trigger conditions generically.

### Failure Engine Is Minimal

The failure taxonomy contains multiple failure types, but the engine currently emits one dominant `governance_control_gap` finding. That is enough for the generic smoke path, but it underuses the taxonomy.

### Storage Is Prototype-Grade

Local JSON is fine for current phases, but it has product limitations:

- latest package is filesystem modification time,
- no concurrency protection,
- no indexing/query,
- no retention model,
- no corruption recovery,
- no migration/versioning,
- no multi-user or multi-agent isolation.

MongoDB is intentionally deferred, but a repository abstraction should exist before adding real business systems.

### API Surface Mixes Primary And Legacy Routes

Primary APIs are `/core/*` and `/integrations/*`. Legacy APIs are still mounted:

- `/demo/*`,
- `/episodes/{episode_id}/trace`,
- `/episodes/{episode_id}/risks`,
- `/episodes/{episode_id}/failure-report`,
- `/episodes/{episode_id}/safety-patch`,
- `/episodes/{episode_id}/replay-result`.

They are documented as legacy, but still available in the same app. This is acceptable for compatibility but risky for future confusion.

### Frontend Still Contains Legacy Components And Types

The active page is clean, but the repository still contains legacy demo components such as `HeroPanel`, `ScenarioSummaryCard`, `ReplayComparison`, `SafetyPatchPanel`, and legacy refund/replay types in `frontend/lib/types.ts`.

This does not affect the active UI, but it increases maintenance noise and search confusion.

## What Is Risky

1. Building a business system now will likely force ID, storage, registry, and policy weaknesses into production paths.
2. Local JSON storage can overwrite fixed smoke artifacts and confuses latest-package behavior.
3. The Integration SDK auto-registers unknown tools in-memory for a request, which is useful for examples but too permissive for real systems.
4. `register_agent`, `register_tool`, `register_policy`, and adapter registration return accepted but do not persist.
5. The policy engine can allow-with-warning when no policy applies. That is reasonable for the current design, but dangerous if business systems assume no policy means safe.
6. Legacy routes remain mounted and could be mistaken for primary APIs by new developers.
7. The runtime lacks explicit package/schema versioning.
8. No deployment configuration exists yet, so operational assumptions are untested.
9. No auth exists; endpoints are local-dev only.
10. MongoDB/MCP plans are documented but not yet mapped to concrete repository interfaces.

## What Is Overbuilt

- Legacy refund demo stack is now larger than its product role. It includes simulation, detector, investigator, patcher, replay, frontend components, docs, and storage artifacts even though it is no longer the main product.
- Graphify/project memory has a lot of old refund-era detail. It is useful historically but can create noise for new agents unless current-state files are read first.
- Some frontend legacy API clients and types remain even though they are no longer primary.

## What Is Underbuilt

- Real registry persistence and management.
- ID generation.
- Package lifecycle/versioning.
- Policy expression language.
- Control verification lifecycle.
- Audit package search/listing.
- Integration SDK HTTP client mode.
- Adapter registration persistence.
- Deployment config.
- Auth/API key enforcement.
- Observability/logging beyond local output.

## Architecture Area Diagnosis

### 1. Product Architecture

Strong direction. The product is now clearly a governance layer, not a refund app. The remaining risk is codebase clutter from legacy proof-flow artifacts.

### 2. Core Runtime

Clean and deterministic. It is still smoke-flow-shaped and uses fixed defaults. It needs parameterized runtime entrypoints before business systems feed many episodes.

### 3. Governance Policy Engine

Good foundational engine. Needs richer matching and stronger default-deny behavior for production integration.

### 4. Risk / Failure / Control Taxonomy

Good vocabulary. Trigger execution and failure mapping are still hardcoded/minimal.

### 5. Integration SDK

Good boundary and examples. Still local-mode-first; not a fully packaged SDK with robust HTTP client, retries, typed errors, or persistence.

### 6. API Surface

Good route coverage for current product. Legacy routes should be grouped, disabled, or namespaced more clearly before public demos.

### 7. Audit Package / Evidence Layer

Strong product asset. Needs listing/search/versioning and better lifecycle semantics.

### 8. Command Center UI

Good current product surface. It is demo-ready for core/integration examples. It is not yet ready for managing real agents/tools/policies.

### 9. Developer Experience

Strong. The docs/examples/checks make the project understandable.

### 10. Test Coverage

Good deterministic coverage. More negative-path, concurrency, API contract, and integration lifecycle tests are needed later.

### 11. Storage / Persistence

Prototype-grade. Appropriate for now; not ready for business-system data.

### 12. Legacy Demo Isolation

Core and integration SDK are protected. Legacy code is still mounted and present, so isolation is partial.

### 13. Monorepo Boundaries

Good initial boundary validation. Needs extension once `business_systems/` exists.

### 14. Readiness For Standalone Business Systems

Not quite ready. Planning can begin, but implementation should wait for a cleanup gate.

### 15. Readiness For MongoDB/MCP Later

Conceptually ready; technically not yet. Add repository interfaces before plugging MongoDB into runtime paths.

### 16. Readiness For Deployment Later

Not ready. Needs environment config hardening, Docker/Cloud Run shape, process startup strategy, auth decision, CORS policy, logging, and persistence.

## Must Fix Before Business Systems

1. Replace fixed runtime IDs with generated or caller-provided IDs.
2. Add repository/storage interfaces for governance packages and registries.
3. Stop treating local seed registries as the runtime source of truth.
4. Define strict behavior for unknown tools, unknown agents, and no-policy matches.
5. Add package/schema version fields.
6. Split or clearly gate legacy `/demo/*` routes from public product routes.
7. Extend boundary validator for future `business_systems/*`.
8. Add API contract tests for integration evaluation and audit package shapes.
9. Add a clean adapter harness for future business-system submissions.
10. Decide whether business-system work writes through SDK/API only or may share Python models.

## Can Wait

- MongoDB implementation.
- MongoDB MCP.
- Auth.
- Deployment.
- Narrative Gemini audit report.
- Real Odoo/Stripe connectors.
- Scenario library.
- Advanced UI route splitting.
- Full policy DSL.

## Recommended Next 3 PRDs

### PRD 20 - Pre-Business-System Cleanup Gate

Focus:

- ID generation,
- storage/repository interfaces,
- registry source abstraction,
- unknown-tool/unknown-agent behavior,
- package schema versioning,
- legacy route isolation,
- stronger boundary checks.

### PRD 21 - First Standalone Business System Planning

Focus:

- choose the first business system,
- define its data model and integration surface,
- decide whether it lives under `business_systems/`,
- define what it may and may not import,
- define how it submits attempts to Agent BlackBox.

### PRD 22 - First Standalone Business System Prototype

Focus:

- build a small separate business system only after PRD 20 cleanup and PRD 21 planning,
- integrate only through SDK/API/contracts,
- use Agent BlackBox for pre-execution governance and audit evidence.

## Validation Results

- Backend tests: passed, 134 tests.
- Python compileall: passed.
- Boundary validation: passed.
- Core smoke CLI: passed.
- Integration SDK smoke CLI: passed.
- Python example dry-runs: passed.
- Frontend typecheck: passed.
- Frontend tests: passed, 12 tests.
- Frontend production build: passed.
- `project_graph.json`: valid JSON.

## Bottom Line

Agent BlackBox is now a credible platform prototype with the right architecture direction. It is not production-ready and should not absorb business-system implementation yet. The next move should be cleanup and platform hardening, not RefundOps or ProcurementOps.
