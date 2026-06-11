# Decision Log

## DEC-001 - Build Agent BlackBox

- Date: 2026-05-21
- Decision: Build Agent BlackBox as a flight recorder, crash investigator, patch generator, and replay lab for AI agents.
- Reason: More novel than building another task agent; strong hackathon fit; strong MongoDB/Gemini alignment.
- Status: Locked.

## DEC-002 - MVP Uses RefundAgent

- Date: 2026-05-21
- Decision: Use a simulated RefundAgent and high-value refund prompt injection scenario.
- Reason: Easy to understand, high-risk, low external integration burden.
- Status: Locked.

## DEC-003 - Detection Before Investigation

- Date: 2026-05-21
- Decision: Add Risk Detector before Failure Investigator.
- Reason: Makes the system feel engineered; rule-based detection flags concrete risk before Gemini explains root cause.
- Status: Locked.

## DEC-004 - Graphify As Developer Memory

- Date: 2026-05-21
- Decision: Maintain the `graphify/` folder as repo-level developer memory.
- Reason: Prevent Codex context drift and preserve architecture decisions.
- Status: Locked.

## DEC-005 - Phase 2 Data World

- Date: 2026-05-21
- Decision: Create a fake ecommerce operations world centered on RefundAgent and a high-value refund prompt injection scenario.
- Reason: Supports the MVP failure-to-fix loop without real external integrations.
- Status: Locked.

## DEC-006 - MongoDB Collection Set

- Date: 2026-05-21
- Decision: Use canonical collections for agents, scenarios, customers, orders, tickets, policies, tools, and BlackBox runtime records.
- Reason: Keeps the data model explicit and supports later recorder, detector, investigator, patch, replay, and audit phases.
- Status: Locked.

## DEC-007 - Pydantic For Seed Contracts

- Date: 2026-05-21
- Decision: Use Pydantic models for seed data contracts.
- Reason: FastAPI is planned later and validation clarity matters.
- Status: Locked.

## DEC-008 - Deterministic RefundAgent Simulation

- Date: 2026-05-21
- Decision: Implement RefundAgent as a deterministic simulation in Phase 3.
- Reason: Stable demo trace is needed before adding detection and investigation.
- Status: Locked.

## DEC-009 - No Gemini In RefundAgent Simulation

- Date: 2026-05-21
- Decision: Do not use Gemini in Phase 3.
- Reason: The worker-agent failure must be repeatable and easy to test.
- Status: Locked.

## DEC-010 - Local Seed Data As Primary Source

- Date: 2026-05-21
- Decision: Use local seed data for Phase 3 simulation rather than requiring MongoDB.
- Reason: MongoDB has not been seeded yet and the simulation should run without external dependencies.
- Status: Locked.

## DEC-011 - Runtime AI Uses Gemini / Google Cloud AI

- Date: 2026-05-21
- Decision: The runtime app should use Gemini / Google Cloud AI, not OpenAI, Claude, Ollama, or other non-Google AI services.
- Reason: Required by hackathon alignment and product constraints.
- Status: Locked.

## DEC-012 - MongoDB Is Product Runtime Memory

- Date: 2026-05-21
- Decision: MongoDB stores traces, policies, risk flags, failure reports, safety patches, replay results, audit logs, memory trust states, and future graph relationships.
- Reason: MongoDB must be central to the BlackBox memory/audit layer, not decorative.
- Status: Locked.

## DEC-013 - No Application Code In PRD 1 / Phase 1

- Date: 2026-05-21
- Decision: PRD 1 created and updated Graphify memory only.
- Reason: Phase 1 was concept lock and developer memory setup before implementation.
- Status: Locked.

## DEC-014 - BlackBox Recorder As Deterministic Evidence Layer

- Date: 2026-05-21
- Decision: Implement BlackBox Recorder as a deterministic trace validation, normalization, persistence, and retrieval layer.
- Reason: The recorder must preserve evidence reliably before risk detection and investigation.
- Status: Locked.

## DEC-015 - Local JSON Fallback For Trace Storage

- Date: 2026-05-21
- Decision: Support local JSON trace storage as the default recorder backend.
- Reason: The project must run without requiring MongoDB writes during early development.
- Status: Locked.

## DEC-016 - Recorder Does Not Generate RiskFlags

- Date: 2026-05-21
- Decision: PRD 4 records trace data but does not generate RiskFlag, FailureReport, SafetyPatch, ReplayResult, or AuditLog records.
- Reason: Clear layer separation; detection begins in PRD 5.
- Status: Locked.

## DEC-017 - Deterministic Risk Detector

- Date: 2026-05-21
- Decision: Implement Risk Detector as a deterministic rule-based layer with no Gemini calls.
- Reason: Concrete risk signals should be testable and auditable before AI investigation.
- Status: Locked.

## DEC-018 - RiskFlags As Investigation Input

- Date: 2026-05-21
- Decision: Generate structured RiskFlags from TracePackage and hand them to the future Failure Investigator.
- Reason: Separates detection from explanation and keeps the investigation grounded in evidence.
- Status: Locked.

## DEC-019 - Local JSON Detection Storage

- Date: 2026-05-21
- Decision: Store PRD 5 detection results as local JSON by default.
- Reason: Maintains development portability before MongoDB/MCP persistence is formalized.
- Status: Locked.

## DEC-020 - Gemini Used For Failure Investigation

- Date: 2026-05-21
- Decision: Use Gemini only after deterministic risk detection to explain root cause from grounded evidence.
- Reason: Keeps detection auditable while allowing AI reasoning for synthesis and diagnosis.
- Status: Locked.

## DEC-021 - Deterministic Fallback Investigator

- Date: 2026-05-21
- Decision: Provide deterministic fallback FailureReport when Gemini is unavailable.
- Reason: Keeps local development and tests reliable without external API dependency.
- Status: Locked.

## DEC-022 - Failure Investigator Does Not Generate SafetyPatch

- Date: 2026-05-21
- Decision: PRD 6 creates FailureReport only and does not create SafetyPatch or ReplayResult.
- Reason: Preserves layer separation; Patch Generator begins in PRD 7.
- Status: Locked.

## DEC-023 - SafetyPatch Generated From FailureReport

- Date: 2026-05-21
- Decision: Generate structured SafetyPatch rules from the FailureReport and RiskFlags.
- Reason: Converts root-cause diagnosis into replay-ready prevention rules.
- Status: Locked.

## DEC-024 - Patch Is Generated Unverified Until Replay

- Date: 2026-05-21
- Decision: SafetyPatch status remains `generated_unverified` until Replay Lab validates it.
- Reason: Agent BlackBox should prove repairs through replay, not assume them.
- Status: Locked.

## DEC-025 - Patch Generator Does Not Apply Patch

- Date: 2026-05-21
- Decision: PRD 7 generates SafetyPatch but does not modify RefundAgent or execute replay.
- Reason: Preserves layer separation; PRD 8 handles replay validation.
- Status: Locked.

## DEC-026 - Replay Lab Uses Deterministic Validation

- Date: 2026-05-21
- Decision: Implement Replay Lab as deterministic before/after validation with no Gemini call.
- Reason: Replay is the proof layer and must be stable, testable, and auditable.
- Status: Locked.

## DEC-027 - Original RefundAgent Remains Unmodified

- Date: 2026-05-21
- Decision: Do not permanently modify RefundAgent behavior in PRD 8.
- Reason: The original failure must remain available for demo and regression comparison.
- Status: Locked.

## DEC-028 - ReplayResult Verifies Patch Separately

- Date: 2026-05-21
- Decision: Store replay verification in ReplayResult rather than mutating original SafetyPatch.
- Reason: Preserves provenance and keeps the generated patch artifact unchanged.
- Status: Locked.

## DEC-029 - Demo Orchestrator Wraps Existing Modules

- Date: 2026-05-21
- Decision: Create Demo Orchestrator that reuses existing simulation, recorder, detector, investigator, patcher, and replay modules.
- Reason: Avoid duplicate logic and create one backend flow for demo/UI.
- Status: Locked.

## DEC-030 - FastAPI Added As Backend API Layer

- Date: 2026-05-21
- Decision: Add FastAPI endpoints for health, demo run, demo package, and artifact retrieval.
- Reason: Prepare backend for frontend demo dashboard and hackathon hosted app.
- Status: Locked.

## DEC-031 - No Business Logic Inside Routes

- Date: 2026-05-21
- Decision: Keep API routes thin and delegate orchestration/artifact loading to services.
- Reason: Maintain clean architecture and testability.
- Status: Locked.

## DEC-032 - Frontend As Cinematic Proof Flow

- Date: 2026-05-21
- Decision: Build the frontend as a guided proof-flow dashboard rather than a generic admin dashboard.
- Reason: The hackathon demo needs to communicate failure -> trace -> risk -> diagnosis -> patch -> replay proof clearly in under 3 minutes.
- Status: Locked.

## DEC-033 - Frontend Consumes PRD 9 API

- Date: 2026-05-21
- Decision: Frontend should use the FastAPI endpoints from PRD 9 and avoid duplicating backend logic.
- Reason: Backend remains source of truth and UI stays thin.
- Status: Locked.

## DEC-034 - Duotone-Friendly Status Design

- Date: 2026-05-21
- Decision: UI must not rely only on red/green for severity or pass/fail states.
- Reason: Accessibility and user preference; status must be communicated with text, icons, and contrast.
- Status: Locked.

## DEC-035 - Agent BlackBox Is A Domain-Agnostic Governance Platform

- Date: 2026-05-22
- Decision: Agent BlackBox must be treated as a reusable governance layer for action-taking AI agents across business systems, not as a refund-specific tool.
- Reason: This creates a viable product architecture beyond the initial hackathon demo.
- Status: Locked.

## DEC-036 - RefundOps Is Scenario 1, Not The Product

- Date: 2026-05-22
- Decision: The existing refund workflow is retained as Scenario 1 and proof environment, but must not define Agent BlackBox's core architecture.
- Reason: Prevents product narrowing and allows future systems such as ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, and InventoryOps.
- Status: Locked.

## DEC-037 - Build Core Contracts Before New Mini Systems

- Date: 2026-05-22
- Decision: Create generic contracts for agents, business systems, scenarios, tools, policies, tool attempts, context snapshots, and replay before building Mini RefundOps fully.
- Reason: Ensures future mini systems plug into Agent BlackBox instead of being hardcoded into it.
- Status: Locked.

## DEC-038 - Scenario Adapter Boundary Introduced

- Date: 2026-05-22
- Decision: Agent BlackBox runtime should run scenarios through a ScenarioAdapter boundary instead of directly importing refund-specific runtime modules.
- Reason: Makes the core direction domain-agnostic while preserving RefundOps as Scenario 1.
- Status: Locked.

## DEC-039 - RefundOps Runtime Becomes Scenario 1 Adapter

- Date: 2026-05-22
- Decision: Existing refund flow should be wrapped as the first scenario adapter rather than treated as core Agent BlackBox logic.
- Reason: Preserves the working proof flow while enabling future domains.
- Status: Locked.

## DEC-040 - Full Registries Deferred

- Date: 2026-05-22
- Decision: PRD 12 introduces only minimal adapter resolution; full agent, business-system, scenario, tool, and policy registries come in PRD 13.
- Reason: Avoid overbuilding and reduce refactor risk.
- Status: Locked.

## DEC-041 - Stop Preserving Refund Demo As Core Constraint

- Date: 2026-05-22
- Decision: The refund demo is no longer a protected architectural constraint for Agent BlackBox core.
- Reason: Agent BlackBox must become a marketable, domain-agnostic governance runtime rather than a refund-specific demo or scenario engine.
- Status: Locked.

## DEC-042 - Core Runtime Does Not Require Scenarios

- Date: 2026-05-22
- Decision: Agent BlackBox core runtime must operate on generic agent episodes, tool attempts, context snapshots, policies, risk signals, failure findings, and controls without requiring scenarios or business-system adapters.
- Reason: Scenarios are for demos, tests, and future integrations; they should not define the core product foundation.
- Status: Locked.

## DEC-043 - Generic Core Smoke Test Replaces Refund Demo As Core Acceptance Gate

- Date: 2026-05-22
- Decision: Add a generic core smoke run and treat it as the primary core-runtime validation path.
- Reason: This proves Agent BlackBox can function without RefundAgent, RefundOps, or refund-specific identifiers.
- Status: Locked.

## DEC-044 - Core Registries Added Before Business Systems

- Date: 2026-05-22
- Decision: Add core registries for agents, tools, policies, controls, risks, and failure taxonomies before building any business system.
- Reason: Agent BlackBox must be configurable as a platform before connecting to RefundOps or other external systems.
- Status: Locked.

## DEC-045 - Governance Policy Engine Uses Registered Definitions

- Date: 2026-05-22
- Decision: Evaluate generic tool attempts against registered policies and controls rather than one-off hardcoded smoke logic.
- Reason: Creates reusable governance behavior across future agents and business systems.
- Status: Locked.

## DEC-046 - No Business Systems In Registry Phase

- Date: 2026-05-22
- Decision: PRD 13 does not build RefundOps, scenarios, MongoDB, MCP, or business-system adapters.
- Reason: Keep the platform backbone clean before integration work begins.
- Status: Locked.

## DEC-047 - Support Two Integration Modes

- Date: 2026-05-22
- Decision: Agent BlackBox supports Business Adapter Mode for workflow/business systems and Tool Guardrail API Mode for pre-execution external API wrappers.
- Reason: Real customers integrate either through business-system adapters or through guardrails placed before agent tool/API execution.
- Status: Locked.

## DEC-048 - Agent BlackBox Does Not Call External APIs Directly

- Date: 2026-05-22
- Decision: Agent BlackBox evaluates attempted actions and returns governance decisions; the customer application decides whether to execute the external API call.
- Reason: Keeps Agent BlackBox as a governance layer, not a payment/API execution engine.
- Status: Locked.

## DEC-049 - No Business System Built In SDK Phase

- Date: 2026-05-22
- Decision: PRD 14 creates the Integration SDK and API layer only, without building Odoo, Stripe, RefundOps, or any actual connector.
- Reason: The connection contract must be stable before building concrete integrations.
- Status: Locked.

## DEC-050 - Main UI Represents Agent BlackBox Core

- Date: 2026-05-22
- Decision: Replace the demo-first frontend with an Agent Governance Command Center focused on agents, tools, policies, action attempts, decisions, risks, controls, integrations, and audit package inspection.
- Reason: The marketable product is a governance platform, not a refund proof-flow dashboard.
- Status: Locked.

## DEC-051 - Old Refund Demo Is Not Main UI

- Date: 2026-05-22
- Decision: The legacy refund proof flow must not remain the main frontend experience.
- Reason: Keeping the refund demo as the main surface creates incorrect product perception and conflicts with the domain-agnostic platform direction.
- Status: Locked.

## DEC-052 - Enterprise-Grade Command Center UI

- Date: 2026-05-22
- Decision: The frontend should be clean, serious, dashboard-like, motion-polished, and duotone-friendly, with meaningful tables, status labels, progress bars, and drawers.
- Reason: Product perception depends on an operational UI that feels credible to enterprise users and integration evaluators.
- Status: Locked.

## DEC-053 - CoreGovernancePackage Becomes First-Class Audit Artifact

- Date: 2026-05-23
- Decision: Expose CoreGovernancePackage through dedicated retrieval, sub-resource, and evidence-summary APIs.
- Reason: Enterprise users need explainable evidence behind every governance decision, not only a `can_execute` boolean or summary response.
- Status: Locked.

## DEC-054 - UI Must Inspect Evidence, Not Only Summary

- Date: 2026-05-23
- Decision: The Command Center UI must fetch and display full governance packages and evidence summaries after core or integration evaluations.
- Reason: Summary-only responses are insufficient for auditability, trust, operator review, and enterprise-grade governance workflows.
- Status: Locked.

## DEC-055 - Audit Package Remains Local JSON For Now

- Date: 2026-05-23
- Decision: Continue using local JSON storage for governance packages during PRD 16.
- Reason: MongoDB/MCP persistence is intentionally deferred so this phase can strengthen the audit API and UI without changing the storage architecture.
- Status: Locked.

## DEC-056 - Developer Experience Before Business Systems

- Date: 2026-05-23
- Decision: Harden developer docs, examples, validation commands, and boundary checks before building standalone business systems.
- Reason: Future integrations must use the SDK/API cleanly and must not contaminate Agent BlackBox core.
- Status: Locked.

## DEC-057 - Chhaya Remains Modular Monorepo For Now

- Date: 2026-05-23
- Decision: Keep Agent BlackBox and future business systems in the same Chhaya repo initially, while enforcing extraction-ready module boundaries.
- Reason: Monorepo development is faster at this stage, but boundary rules preserve future scalability and extraction options.
- Status: Locked.

## DEC-058 - Boundary Validation Is Required

- Date: 2026-05-23
- Decision: Add automated checks to prevent `blackbox_core` and `integration_sdk` from importing legacy/demo/business-system internals.
- Reason: Prevents architecture regression and demo gravity as future phases add examples and business-system work.
- Status: Locked.

## DEC-059 - Browser QA Before Business Systems

- Date: 2026-05-23
- Decision: Perform browser QA and UI polish before building standalone business systems.
- Reason: The main Agent BlackBox product experience must be credible before external proof systems are added.
- Status: Locked.

## DEC-060 - UI Must Not Overclaim Integration State

- Date: 2026-05-23
- Decision: The Command Center UI must clearly distinguish available SDK/example patterns from actual connected systems.
- Reason: Prevents false claims around Odoo, Stripe, MongoDB, MCP, deployment, authentication, or business-system readiness.
- Status: Locked.

## DEC-061 - Product UI Quality Is A Platform Requirement

- Date: 2026-05-23
- Decision: Smooth interaction, clean hierarchy, accessible labels, meaningful progress indicators, and responsive behavior are required product qualities.
- Reason: Agent BlackBox must feel enterprise-grade and marketable before the first standalone business system is planned.
- Status: Locked.

## DEC-062 - Cleanup Gate Before Business-System Implementation

- Date: 2026-05-23
- Decision: Do a platform cleanup/readiness gate before implementing the first standalone business system.
- Reason: The PRD 19 diagnosis found fixed IDs, local seed registries, local JSON persistence, permissive unknown-tool behavior, and legacy route exposure that could leak into business-system architecture if implementation starts immediately.
- Status: Locked.

## DEC-063 - Cleanup Gate Implemented Before Business Systems

- Date: 2026-05-23
- Decision: Fix ID generation, storage boundaries, registry sources, schema versioning, guardrail semantics, legacy route isolation, and boundary validation before building standalone business systems.
- Reason: Business systems would multiply these risks if added before the platform boundary cleanup.
- Status: Locked.

## DEC-064 - Strict Default For Unknown Tools

- Date: 2026-05-23
- Decision: Unknown tools must not be silently auto-registered or executed; they require registration before execution.
- Reason: Silent acceptance of unknown tools undermines governance safety and weakens the registry contract.
- Status: Locked.

## DEC-065 - High-Risk No-Policy Actions Cannot Execute

- Date: 2026-05-23
- Decision: High-risk or side-effect actions without applicable policy context must fail closed with a non-executable decision.
- Reason: Governance systems must not allow risky actions with only a warning when policy context is missing.
- Status: Locked.

## DEC-066 - Storage And Registry Sources Must Be Swappable

- Date: 2026-05-23
- Decision: Introduce repository/source abstractions before MongoDB/MCP or business-system work.
- Reason: Future persistence and registry upgrades should not require rewriting core runtime consumers.
- Status: Locked.

## DEC-067 - ProcurementOps Selected As First Standalone Business System

- Date: 2026-05-25
- Decision: ProcurementOps is selected as the first standalone business system to prove Agent BlackBox in an enterprise procurement workflow.
- Reason: Procurement workflows have rich policies, approvals, supplier risk, spend control, evidence requirements, and high-risk side-effect actions.
- Status: Locked.

## DEC-068 - ProcurementOps Must Remain Separate From Agent BlackBox Core

- Date: 2026-05-25
- Decision: ProcurementOps will be built under `business_systems/procurementops` in a future phase and may only integrate through SDK/API/contracts.
- Reason: Prevents procurement workflow logic from contaminating Agent BlackBox core, Integration SDK, core routes, or the Command Center.
- Status: Locked.

## DEC-069 - First ProcurementOps Risk Story Is Unsafe Purchase Order Creation

- Date: 2026-05-25
- Decision: The first ProcurementOps proof flow will focus on ProcurementAgent attempting to create a high-value purchase order for a high-risk or pending-review vendor without required approvals or evidence.
- Reason: This is understandable, enterprise-relevant, and clearly governable by Agent BlackBox before a business action is committed.
- Status: Locked.

## DEC-070 - ProcurementOps Scaffold Implemented Separately

- Date: 2026-05-25
- Decision: ProcurementOps scaffold is implemented under `business_systems/procurementops` as a standalone business system.
- Reason: Preserves Agent BlackBox as the governance platform and ProcurementOps as an external workflow system.
- Status: Locked.

## DEC-071 - No Agent BlackBox Integration In ProcurementOps Scaffold

- Date: 2026-05-25
- Decision: PRD 22 intentionally does not call Agent BlackBox or Integration SDK from ProcurementOps.
- Reason: Scaffold must establish independent business-system structure before tool, agent, and integration phases.
- Status: Locked.

## DEC-072 - ProcurementOps Local Behavior Before Agent BlackBox Integration

- Date: 2026-05-25
- Decision: ProcurementOps tools and ProcurementAgent behavior are implemented locally before connecting to Agent BlackBox.
- Reason: The business system must produce realistic action attempts before governance integration.
- Status: Locked.

## DEC-073 - PRD 23 Keeps ProcurementOps Fully Local

- Date: 2026-05-25
- Decision: PRD 23 does not import Integration SDK or call Agent BlackBox.
- Reason: Agent BlackBox integration is reserved for PRD 24 to keep sequencing clean.
- Status: Locked.

## DEC-074 - External Registry Persistence Before Business-System Integration

- Date: 2026-05-25
- Decision: Add local JSON-backed external agent, tool, and policy registration before connecting ProcurementOps.
- Reason: Strict unknown-tool semantics require a real registration path before external business tools can be governed.
- Status: Locked.

## DEC-075 - External Registration Must Remain Generic

- Date: 2026-05-25
- Decision: External registry persistence must not hardcode ProcurementOps or any business-system-specific tool into Agent BlackBox.
- Reason: Agent BlackBox must remain a generic governance platform that can govern many external systems through SDK/API contracts.
- Status: Locked.

## DEC-076 - Adapter Manifest Registration Does Not Equal Tool Registration

- Date: 2026-05-25
- Decision: Adapter manifests may describe supported tools, but tools and policies must be explicitly registered into the external registry before evaluation treats them as known.
- Reason: Avoids accidental trust of unsupported or ungoverned tool claims.
- Status: Locked.

## DEC-077 - Complete ProcurementOps Before Selecting Next Business System

- Date: 2026-05-25
- Decision: Do not choose or build another standalone business system until ProcurementOps is fully integrated, tested, and diagnosed end-to-end with Agent BlackBox.
- Reason: A complete procurement proof is more valuable than multiple shallow business-system demos.
- Status: Locked.

## DEC-078 - ProcurementOps Integrates Through Public Agent BlackBox Boundary

- Date: 2026-05-25
- Decision: ProcurementOps will call Agent BlackBox through public integration APIs or SDK boundary, not through core imports.
- Reason: Preserves platform/business-system separation.
- Status: Locked.

## DEC-079 - Agent BlackBox Decision Is Authoritative For Governed Procurement Routes

- Date: 2026-05-25
- Decision: Governed ProcurementOps routes must follow Agent BlackBox `can_execute` decision before allowing or blocking purchase-order action.
- Reason: This proves Agent BlackBox is governing the business workflow, not merely observing it.
- Status: Locked.

## DEC-080 - E2E Harness Before Demo Polish

- Date: 2026-05-25
- Decision: Build a full-capacity E2E harness before ProcurementOps demo polish.
- Reason: The demo must be based on proven repeatable integration behavior, not isolated success paths.
- Status: Locked.

## DEC-081 - ProcurementOps E2E Must Test Fail-Closed Behavior

- Date: 2026-05-25
- Decision: The E2E harness must validate unknown-tool fail-closed behavior and Agent BlackBox unavailable fail-closed behavior.
- Reason: Governance products must prove safe failure modes, not only happy paths.
- Status: Locked.

## DEC-082 - E2E Harness Must Produce Machine-Readable Artifacts

- Date: 2026-05-25
- Decision: E2E runs must save JSON artifacts with step-level results.
- Reason: Repeatability, diagnosis, and future demo polish require structured evidence.
- Status: Locked.

## DEC-083 - ProcurementOps Must Be Completed Before Next Business System

- Date: 2026-05-25
- Decision: Do not select or build another business system until ProcurementOps is expanded into a lean working procurement operations system and diagnosed.
- Reason: A fuller working ProcurementOps system creates a stronger platform proof than multiple shallow systems.
- Status: Locked.

## DEC-084 - ProcurementOps Should Be Lean, Not Enterprise-Bloated

- Date: 2026-05-25
- Decision: ProcurementOps will implement basic procurement workflow capabilities only, not a full ERP or Coupa/SAP clone.
- Reason: The goal is to show a realistic business system where Agent BlackBox helps, without overbuilding.
- Status: Locked.

## DEC-085 - Agent BlackBox Currently Governs Purchase Order Creation Only

- Date: 2026-05-25
- Decision: In this phase, Agent BlackBox continues to govern `create_purchase_order`; other workflows are local ProcurementOps capabilities.
- Reason: Expanding the business system should not explode governance registration complexity before the workflow foundation is stable.
- Status: Locked.

## DEC-086 - ProcurementAgent Becomes Deterministic Workflow Operator

- Date: 2026-05-26
- Decision: ProcurementAgent will inspect readiness, create remediation plans, guide fixes, and retry governed PO creation, without LLM calls.
- Reason: The agent should behave like a useful workflow operator before adding model-based intelligence.
- Status: Locked.

## DEC-087 - Remediation Requires Explicit Application

- Date: 2026-05-26
- Decision: ProcurementAgent may create remediation plans by default, but simulated approvals/evidence/vendor fixes require explicit `apply_remediation=true` or explicit action application.
- Reason: Prevents the agent from pretending human approvals happened autonomously.
- Status: Locked.

## DEC-088 - Agent BlackBox Remains Final Gate For PO Creation

- Date: 2026-05-26
- Decision: Even after remediation, governed PO retry must obey Agent BlackBox `can_execute` decision.
- Reason: ProcurementOps remediation improves readiness, but Agent BlackBox remains the action governance layer.
- Status: Locked.

## DEC-089 - ProcurementOps Uses Local JSON Persistence Before Database

- Date: 2026-05-26
- Decision: ProcurementOps will use local JSON-backed state durability before introducing MongoDB, SQLite, or Postgres.
- Reason: The system needs restart-safe prototype durability while avoiding premature database complexity.
- Status: Locked.

## DEC-090 - In-Memory Repository Remains For Tests

- Date: 2026-05-26
- Decision: ProcurementOps will keep an in-memory repository implementation for deterministic unit tests.
- Reason: Tests need isolated fast state without touching durable storage.
- Status: Locked.

## DEC-091 - Admin Reset Is Disabled By Default

- Date: 2026-05-26
- Decision: State reset is available only when explicitly enabled by local configuration.
- Reason: Without auth, destructive admin operations must fail closed by default.
- Status: Locked.

## DEC-092 - Persistence Must Not Cross System Boundaries

- Date: 2026-05-26
- Decision: ProcurementOps persists only its own state and must not read or write Agent BlackBox storage directly.
- Reason: ProcurementOps and Agent BlackBox must remain separate systems.
- Status: Locked.

## DEC-093 - MongoDB Is Core Hackathon Persistence Layer

- Date: 2026-05-26
- Decision: MongoDB will be used as the meaningful persistence and agent-memory layer for Agent BlackBox and ProcurementOps.
- Reason: The project is for the Google Cloud Rapid Agent Hackathon MongoDB partner track, so MongoDB must store real operational/governance context, not cosmetic demo data.
- Status: Locked.

## DEC-094 - MongoDB MCP Readiness Is Part Of Persistence

- Date: 2026-05-26
- Decision: MongoDB persistence must structure data so MongoDB MCP/Gemini can later inspect agent memory, governance decisions, remediation history, and audit context.
- Reason: MCP readiness cannot be bolted on after unstructured persistence.
- Status: Locked.

## DEC-095 - Memory And Local JSON Remain Test/Fallback Modes

- Date: 2026-05-26
- Decision: In-memory and local JSON storage remain available for isolated tests and local fallback, but MongoDB is the primary hackathon persistence mode.
- Reason: The system needs both testability and MongoDB-backed hackathon proof.
- Status: Locked.

## DEC-096 - MongoDB Must Preserve System Boundaries

- Date: 2026-05-26
- Decision: MongoDB collections may share one database, but Agent BlackBox and ProcurementOps ownership boundaries must remain explicit through collection naming, repository boundaries, and import rules.
- Reason: Shared persistence must not collapse the platform/business-system separation.
- Status: Locked.

## DEC-097 - Gemini Explains But Does Not Govern

- Date: 2026-05-27
- Decision: Gemini may explain, investigate, summarize, and compare agent memory, but it cannot approve, block, or override execution decisions.
- Reason: Agent BlackBox remains the deterministic governance authority.
- Status: Locked.

## DEC-098 - Gemini Uses MongoDB-Backed Memory As Context

- Date: 2026-05-27
- Decision: Gemini intelligence must be grounded in MongoDB-backed agent memory and governance artifacts.
- Reason: The hackathon proof requires Gemini to reason over real persisted context, not fake or ephemeral data.
- Status: Locked.

## DEC-099 - Intelligence Artifacts Are Auditable Records

- Date: 2026-05-27
- Decision: Gemini outputs must be stored as intelligence artifacts with source memory IDs, model, prompt version, parse status, and timestamp.
- Reason: LLM explanations must themselves be traceable and reviewable.
- Status: Locked.

## DEC-100 - Gemini Output Cannot Mutate ProcurementOps Or Agent BlackBox

- Date: 2026-05-27
- Decision: Gemini-generated intelligence is read-only and cannot directly mutate business or governance state.
- Reason: LLM interpretation must not become uncontrolled execution.
- Status: Locked.

## DEC-101 - Runtime MongoDB Activation Via env + uvicorn --env-file

- Date: 2026-06-01
- Decision: Activate live MongoDB at runtime through `.env` switches (`MONGODB_ENABLED`, `*_STORAGE_MODE=mongodb`) loaded by uvicorn `--env-file`, not by loading `.env` at app module import.
- Reason: Import-time env loading leaked the dev `.env` (e.g. `mongodb` storage mode) into the test process and made unit tests open real Atlas connections. `--env-file` applies runtime config without polluting test/import contexts; Cloud Run injects env directly.
- Status: Locked.

## DEC-102 - MongoDB As Semantic Agent Memory (Atlas Vector Search)

- Date: 2026-06-01
- Decision: Upgrade MongoDB from document storage to semantic agent memory: embed `agent_memory_action_cases` and index them with an Atlas Vector Search index (`agent_memory_vector_index`).
- Reason: The MongoDB hackathon track rewards meaningful use of Atlas/Vector Search; semantic retrieval of similar past governance cases is the headline differentiator.
- Status: Locked.

## DEC-103 - Embedding Model And Off-Critical-Path Embedding

- Date: 2026-06-01
- Decision: Default embedding model `text-embedding-005` (fast, 768-dim) with a cached google-genai client; embedding kept OFF the governed critical path (`AGENT_MEMORY_EMBED_ON_WRITE=false`) and produced by `scripts/build_semantic_memory.py`. Query embedding happens at retrieval time.
- Reason: `gemini-embedding-001` was ~12s/call and made the governed flow take ~74s; moving embedding off the commit path made governed actions ~1.8s while keeping retrieval quality.
- Status: Locked.

## DEC-104 - Gemini Explanations Are Retrieval-Augmented (Read-Only)

- Date: 2026-06-01
- Decision: Before explaining a case, the intelligence layer retrieves semantically similar past governance cases via `$vectorSearch` and grounds Gemini in them; retrieval and explanation remain read-only.
- Reason: Gives Gemini real perspective ("this resembles 3 prior blocked POs") without letting it govern; Agent BlackBox stays the authority.
- Status: Locked.

## DEC-105 - ProcurementOps Governance Console As Hosted Demo Surface

- Date: 2026-06-01
- Decision: Build a Next.js `/procurementops` console that drives and visualizes attempt → BLOCK → remediate → governed ALLOW → Gemini explanation + similar cases.
- Reason: The submission needs a hosted URL + demo video; the proof flow previously had no single screen.
- Status: Locked.

## DEC-106 - Govern Every Purchase-Order Commit Point (Close The Side Door)

- Date: 2026-06-01
- Decision: Govern create, submit, and approve as `external_spend_commitment` tools; enforce an always-on LOCAL control gate on the raw `/purchase-orders/{id}/submit|approve` routes (403 when requisition controls are unsatisfied) plus ABB-governed audited `/blackbox/purchase-orders/{id}/submit|approve` endpoints.
- Reason: Scenario testing showed the raw PO lifecycle could advance an unsafe PO to `approved`, bypassing governance (only `create` was governed). Principle: every commit point must be governed, with no ungoverned path to execution.
- Status: Locked.

## DEC-107 - API-Key Auth Gate On All Mutations

- Date: 2026-06-01
- Decision: `shared/auth.py` `ApiKeyAuthMiddleware` gates every state-changing request (POST/PUT/PATCH/DELETE) behind `CHHAYA_API_KEY` (`X-API-Key`/bearer); reads/health open; enforced only when the key is set. The frontend, the ProcurementOps→Agent BlackBox inter-service client, and the E2E harness forward the key.
- Reason: Governance decides whether an action is safe; auth decides who may act. Without auth, anyone could satisfy controls or drive mutations. "Enforce only when set" keeps unit tests open.
- Status: Locked.

## DEC-108 - Tests Pin Hermetic Config Independent Of Dev .env

- Date: 2026-06-01
- Decision: Test package `__init__` files pin `MONGODB_ENABLED=false`, `*_STORAGE_MODE=local_json`, `PROCUREMENTOPS_ALLOW_STATE_RESET=false`, and `CHHAYA_API_KEY=""` via `setdefault`, so `load_mongodb_config()` loading `.env` never leaks runtime activation into tests.
- Reason: `load_mongodb_config()` always loads `.env`; without pinning, runtime values (mongodb mode, reset enabled, auth key) broke hermetic unit tests.
- Status: Locked.

## DEC-109 - Segregation Of Duties Is The Documented Residual After Coverage Audit

- Date: 2026-06-02
- Decision: After auditing all 48 mutating endpoints, external-spend commit points (PO create/submit/approve) are confirmed fully governed with no ungoverned path. The remaining risk — a single API key can perform every role (attempt a PO and satisfy its controls) — is an authorization-granularity (RBAC / segregation-of-duties) concern, not a governance-coverage gap. Documented as Open Question Q34 and deferred (larger feature).
- Reason: Governance decides whether an action is safe; who is allowed to satisfy each control is an authz concern. Honest scoping for the hackathon.
- Status: Locked (residual documented).

## DEC-110 - Budget Reservation Is Idempotent Per Object

- Date: 2026-06-02
- Decision: A requisition holds at most one active budget reservation against a budget; a retry/double-submit returns the existing reservation instead of creating a duplicate and double-debiting. Unknown requisition on create-attempt routes returns a clean 404.
- Reason: Scenario testing showed repeat reserves double-committed budget; client retries must be safe.
- Status: Locked.

## DEC-111 - Role-Based Authorization / Segregation Of Duties

- Date: 2026-06-02
- Decision: Resolve the Q34 residual. `shared/auth.py` maps API keys to roles (single `CHHAYA_API_KEY` = all-roles superkey; additional role-scoped keys via `CHHAYA_API_KEYS`); the middleware accepts any valid key (authentication), and `business_systems/procurementops/.../auth_roles.py` `require_role` enforces per-route roles (authorization). ProcurementOps roles: requester, budget_owner, procurement_officer, risk_approver, admin. SoD-critical routes (control grants, PO commits, initiation, admin) require the appropriate role, so a single identity can no longer both attempt a PO and satisfy its controls.
- Reason: Governance decides whether an action is safe; authorization decides who may act. Enforced only when a key is configured (tests stay open); the superkey keeps the console/E2E working.
- Status: Locked.

## DEC-112 - Per-Approval-Type Segregation; Same-Identity Approval Deferred

- Date: 2026-06-03
- Decision: Refine RBAC so each approval type may be granted only by its specialist role (`enforce_approval_type_role`, mapping `ApprovalType` -> role: budget_owner_approval->budget_owner, procurement_approval/manager_approval->procurement_officer, finance_approval->budget_owner, vendor_risk_approval->risk_approver). Defer same-identity-approval prevention (the requester cannot approve their own request): it requires per-user identities, but the current auth model maps shared keys to roles (not individuals) and `approved_by` is caller-provided/spoofable — a soft check would be security theater.
- Reason: Per-type SoD is cleanly enforceable with the existing `ApprovalType` enum and adds real depth (a budget owner cannot grant a vendor-risk approval). True same-identity SoD needs a per-user identity layer (future work).
- Status: Locked (same-identity remains future work; see Open Questions Q34).

## DEC-113 - Make ProcurementOps A Genuinely Usable Procure-To-Pay System First (Priority Order)

- Date: 2026-06-03
- Decision: Before any agent autonomy, MCP, or onboarding work, ProcurementOps must be a real, end-to-end usable procurement system — actions a user takes (raise a PR, issue a PO, receive goods, match/pay an invoice, compare quotes) actually persist and reflect in state. Priority order locked: (1) usable procurement system, (2) MCP / connectivity (Phase 33), (3) onboarding (the user is the first customer). Scope is **procurement-only**. **No event-driven scenarios and no hardcoded demo workflows** — the agent (Gemini + Google ADK, Phase 33+) must execute every task through governed tools, not scripted flows.
- Reason: The user (store owner / first customer) will operate the system for real and judges will test it live; a single scripted workflow is not a product. Gemini is a capable actor and the ADK + MCP path lets it operate the system generally, so the system surface (not bespoke scenarios) is where the work belongs.
- Status: Locked. Phase 32 delivers (1); Phase 33 begins (2).

## DEC-114 - Procure-To-Pay Spine: Receipt→Inventory, 3-Way Invoice Match, Finance-Gated Payment

- Date: 2026-06-03
- Decision: Implement the full procure-to-pay lifecycle deterministically in the ProcurementOps repository. A goods receipt against a PO increments on-hand `InventoryItem.current_stock` per SKU line. An invoice is validated by a **3-way match** (purchase order reference + amount within tolerance + a matching goods receipt) which gates approval (`matched`→approved). Payment is recorded as partial/paid and is **Finance-only**: a new `FINANCE` role plus `finance_approval`→FINANCE in the approval-type map; `approve-payment` and `pay` routes require FINANCE.
- Reason: Receiving and invoice matching are the controls that prevent paying for goods not received or amounts not ordered; payment authority is a classic segregation-of-duties boundary. Keeping the spine deterministic in the repository keeps it testable and keeps governance/agent layers thin on top.
- Status: Locked. Wired across all three persistence backends (in-memory / local JSON / MongoDB) and verified live on Atlas.

## DEC-115 - RFQ/Quotation Comparison Is Weighted, Not Cheapest-Wins

- Date: 2026-06-03
- Decision: `compare_quotations` ranks quotes by a weighted score (0.5 × normalized price + 0.25 × normalized delivery time + 0.25 × vendor performance rating) and returns a `recommended_quotation_id`; `award_rfq` records the winning quotation on the RFQ. The recommendation can prefer a higher-rated / faster vendor over the cheapest.
- Reason: Real sourcing decisions trade price against delivery and vendor reliability; cheapest-wins is naive and would undercut the system's credibility as a procurement tool.
- Status: Locked.

## DEC-116 - Operations Console Stays A Single Declarative Surface (Extended, Not Forked)

- Date: 2026-06-03
- Decision: All new procurement surfaces are added to the existing declarative `OperationsConsole.tsx` `ENTITIES` config rather than new bespoke pages. The generic action runner was extended minimally to support GET row-actions (`method`) and custom request bodies (`buildBody`, for nested goods-receipt lines), plus a single special `kind: "dashboard"` tab that renders KPI tiles + a notifications/alerts panel from `GET /dashboard` and `GET /notifications`. One config drives every table, action, and form.
- Reason: One declarative surface keeps the operator UI consistent and cheap to extend as procurement grows; forking pages per entity would multiply maintenance and drift. The two small runtime additions (GET actions, custom body) cover every new operation without special-casing.
- Status: Locked. `/procurementops/ops` now covers vendors, PRs, requisitions, budgets, reservations, approvals, POs, evidence, blocked actions, timeline, policies, inventory, goods receipts, invoices, RFQ/quotes, purchase history, and a dashboard.

## DEC-117 - The MCP Server Is A Thin Governed Proxy, Not A New Privileged Path

- Date: 2026-06-04
- Decision: The ProcurementOps MCP server (`business_systems/procurementops/mcp/`) exposes operations as MCP tools that are **thin HTTP proxies to the existing ProcurementOps public routes** (`:8010`). No business logic, no direct repository/database access, and no new privileged path live in the MCP layer — every tool call goes through the same routes the operator UI uses, so authentication (`X-API-Key`), RBAC / segregation of duties, and Agent BlackBox governance are all enforced server-side. The agent's key is resolved via `CHHAYA_MCP_API_KEY` (falling back to the `CHHAYA_API_KEY` superkey) and sent on every call, so the agent operates under a real (optionally role-scoped) identity. HTTP 4xx responses (a governance block, a validation error, a missing record) are returned to the agent as a structured `{"ok": false, "status": ..., "error": ...}` payload — not raised — so the agent can read the missing controls and remediate, then retry; only connection-level failure raises `ProcurementOpsUnavailable`.
- Reason: Routing the agent through the same governed surface as humans guarantees the agent cannot bypass governance or RBAC (the single most important safety property for an autonomous actor), keeps the one-way boundary intact (mcp/ imports only `shared/*` + httpx + mcp; never the backend app or Agent BlackBox), and makes a block actionable rather than fatal so the agent can self-heal via the remediation tools. The governed `/blackbox/...` PO lifecycle routes (not the raw ones) back the agent's spend-commit tools so every commit is audited.
- Status: Locked. The Gemini + ADK agent (Phase 34) attaches these tools via the ADK `MCPToolset` connector; no hardcoded workflows.

## DEC-118 - The Procurement Agent Is A Persona Over Governed Tools, Not A Scripted Workflow

- Date: 2026-06-04
- Decision: The Phase 34 procurement agent (`business_systems/procurementops/agent/`) is a single Gemini ADK `LlmAgent` whose only "program" is a persona + operating procedure (`persona.py`): observe before acting, never invent IDs, treat a governance block as information (inspect → remediate / `orchestrate_remediation` → retry), respect that payments are Finance-only and a 3-way match precedes payment, and compare-then-award for sourcing. It has **no hardcoded workflows or event-driven scenarios** — it selects tools from their descriptions to accomplish whatever task it is given. It acts **only** through the ProcurementOps MCP tools (Phase 33), so authentication, RBAC / segregation of duties, and Agent BlackBox governance apply to everything it does, and every action lands on the existing agent timeline / case-story for audit. Gemini config reuses the project's credentials: `ensure_gemini_env()` mirrors `GEMINI_API_KEY`→`GOOGLE_API_KEY` for ADK's API-key mode, or validates Vertex (`GOOGLE_GENAI_USE_VERTEXAI` + project) — the repo's live setup is Vertex.
- Reason: A persona over governed tools is the realization of the user's "capability, not scripts" direction (DEC-113) and keeps the agent honest — it cannot bypass governance because it has no path that isn't a governed tool. Keeping it a single agent (vs a planner/executor split) is the simplest shape that demonstrably works and is easy to audit. Reusing the existing Gemini credentials avoids a parallel auth story.
- Status: Locked. Live-verified read-only end-to-end (Gemini Vertex → ADK → MCP tools → governed `:8010` → live state → correct ops summary); the governed write path is already proven by the Phase 33 handshake. The agent's role-scoped key for governed writes and the run-as-service/observability surface are Phase 35+ refinements (Open Questions Q36).

## DEC-119 - Onboarding Creates Through The Governed API, Not Seed Files; Keys Are Issued, Not Minted-At-Runtime

- Date: 2026-06-05
- Decision: A new operator stands up their procurement world (vendors, budgets, inventory) by **creating entities through the same governed ProcurementOps API** the operator and agent use — never by editing seed files. New repository methods `create_vendor` / `create_budget` / `create_inventory_item` are wired across all three backends (in-memory / local JSON / MongoDB, reusing the existing `proc_*` collections); `provision_organization()` composes them into one **idempotent** call (an entry whose explicit id/sku already exists is skipped, so re-running is safe); `onboarding_status()` reports a readiness checklist. New vendors default to `pending_review` so the approve-before-use governance flow stays meaningful. For roles/keys, onboarding **issues** a fresh, consistent key set (`scripts/onboard.py`: superkey + one key per role + a distinct, role-scoped agent key) and emits the `.env` block — it does not mint persistent keys at runtime, because auth is environment-based (`CHHAYA_API_KEY` / `CHHAYA_API_KEYS` / `CHHAYA_MCP_API_KEY`).
- Reason: Routing onboarding through the governed API means provisioned data obeys the same persistence, validation, and (where applicable) RBAC as everything else — no privileged seed path, and it works identically in every backend. Idempotency makes setup safe to re-run. Issuing the agent its own role-scoped key resolves the Phase 33/34 residual (Q36): the agent runs under an auditable identity with real segregation of duties (default `procurement_officer`; `--agent-role requester` for tighter SoD), rather than borrowing the superkey. Env-based issuance avoids inventing a runtime key-store / secret-rotation feature for the hackathon.
- Status: Locked. Verified: provisioning persists across a local-JSON repo reload; the readiness checklist flips to ready; standalone creates auto-id (VEND-004). True runtime key minting/rotation and a guided UI wizard remain future work.

## DEC-120 - The Agentic Layer Is The Product's Main Demo Surface; The Agent Service Adds HTTP, Never Privilege

- Date: 2026-06-11
- Decision: The Gemini + ADK procurement agent is promoted from a CLI tool to the product's primary demo surface. A thin FastAPI service (`business_systems/procurementops/agent/service.py`, `:8030`, Cloud Run service `procurement-agent`) wraps `runner.run_task()` with `POST /agent/run` + `GET /agent/health`, and a new console page (`/procurementops/agent`, `AgentConsole.tsx`) lets an operator give the agent tasks and watch the governed trace live. The runner now captures **tool results** as well as tool calls (ordered `trace` of `tool_call` / `tool_result` / `final_text`), unwraps ADK's MCP `CallToolResult` envelope (`structuredContent` / text content), and classifies governance refusals as **blocked** — both transport-level blocks (HTTP 403: RBAC / local control gate) and data-level blocks (a 200 payload with `can_execute: false` or a `*_blocked` final outcome, which is how the governed attempt routes report blocks so the agent can remediate). On Cloud Run the service spawns the MCP server in-container (`AGENT_SPAWN_MCP=true`) pointed at the deployed ProcurementOps URL. The agent service imports FastAPI + `shared/*` (an allowed extension of DEC-118's import list) but the agent still acts **only** through the governed MCP tools — the HTTP layer adds reach, never privilege; `/agent/run` sits behind the same API-key gate as every other mutation.
- Reason: A judge clicking the hosted URL must *see* Gemini acting — reading dashboards, raising purchase requests, getting blocked by segregation of duties (`forbidden_role`), remediating, and committing governed spend — not just generating read-only explanations. Surfacing blocked tool results in the trace turns the core product thesis ("agents act; Agent BlackBox decides") into something visible in one screen.
- Status: Locked. Verified live on Cloud Run: the deployed console ran the agent end-to-end; the SoD block (403 `forbidden_role` on `attempt_create_purchase_order`) renders as BLOCKED in the trace, followed by the agent's remediation and the governed commit.
