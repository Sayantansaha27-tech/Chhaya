# API Registry

PRD 9 added the first Agent BlackBox HTTP API layer using FastAPI.

The API layer orchestrates and reads existing backend artifacts. It does not introduce frontend UI, MongoDB MCP, Audit Report generation, authentication, deployment, or new detector/investigator/patch/replay behavior.

PRD 11 clarified that the existing `/demo` routes currently run the default scenario:

- Scenario 1: `refund_prompt_injection_001`
- Business-system framing: RefundOps proof environment

PRD 12 added a ScenarioAdapter boundary and lets `POST /demo/run` accept an optional `scenario_id` query parameter. It still defaults to legacy Scenario 1.

PRD 12.1 added generic Agent BlackBox core endpoints. These endpoints do not call RefundAgent, RefundOps, or scenario modules.

PRD 13 enhances the core endpoints with registry status and governance decision output.

PRD 14 adds Integration SDK endpoints for Business Adapter Mode and Tool Guardrail API Mode. These routes do not call external systems.

PRD 15 makes `/core/*` and `/integrations/*` the primary frontend API surface for the Agent Governance Command Center. Legacy `/demo/*` routes remain implemented but are not the primary UI path.

PRD 20 adds schema version fields to core/integration artifacts, registry source metadata to registry status responses, strict unknown-tool/no-policy guardrail semantics, and legacy warning metadata on `/demo/*` and `/episodes/*`.

## Implemented Routes

Phase 17 documents the public product API surface for developer onboarding.

Primary public APIs:

- `/core/*`
- `/integrations/*`

Legacy proof-of-concept APIs:

- `/demo/*`
- `/episodes/EP-REFUND-001/*`

The legacy routes remain implemented for historical proof-flow compatibility, but they are not primary product APIs and should not be used for new integrations.

Phase 16 frontend consumes the implemented core, audit/evidence, and integration routes through `frontend/lib/api.ts`.

### GET /core/health

- Status: Implemented
- Purpose: Return generic Agent BlackBox core runtime health.
- Response: core status, service name, runtime availability, registry source/schema/counts, and `demo_runtime_required = false`.
- Related component: CoreApiRouter, BlackBoxCoreRuntime
- Frontend consumer: Agent Governance Command Center
- Refund dependency: None.

### POST /core/smoke-run

- Status: Implemented
- Purpose: Run the generic Agent BlackBox core smoke flow and persist a CoreGovernancePackage.
- Response: `schema_version`, `episode_id`, `tool_attempt_id`, `package_id`, `package_url`, `evidence_summary_url`, `governance_decision`, `missing_controls`, `governance_status`, `risk_count`, `failure_finding_count`, `safety_control_count`, and `replay_verification_status`.
- Related component: CoreApiRouter, BlackBoxCoreRuntime
- Frontend consumer: Agent Governance Command Center
- Refund dependency: None.

### GET /core/registries/status

- Status: Implemented
- Purpose: Return local seed registry counts and source metadata for the Agent BlackBox core registry layer.
- Response: `RegistryStatus` with `source_type` and `schema_version`.
- Related component: CoreApiRouter, RegistrySeed
- Frontend consumer: Agent Governance Command Center
- Refund dependency: None.

### GET /core/governance-packages/latest

- Status: Implemented in Phase 16
- Purpose: Return the latest locally stored CoreGovernancePackage.
- Response: `CoreGovernancePackage` with `episode_id`, `package_url`, and `evidence_summary_url` helper fields.
- Missing state: 404 with instructions to run `POST /core/smoke-run` first.
- Related component: CoreGovernancePackageAPI, AuditPackageStorage
- Frontend consumer: Agent Governance Command Center audit package panel
- Refund dependency: None.

### GET /core/governance-packages/{episode_id}

- Status: Implemented in Phase 16
- Purpose: Return a CoreGovernancePackage by episode ID.
- Response: `CoreGovernancePackage` with retrieval helper URLs.
- Missing state: 404 with clear episode-specific detail.
- Related component: CoreGovernancePackageAPI, AuditPackageStorage
- Frontend consumer: Agent Governance Command Center audit package panel
- Refund dependency: None.

### GET /core/episodes/{episode_id}/decision

- Status: Implemented in Phase 16
- Purpose: Return only the GovernanceDecision evidence for an episode.
- Response: episode ID, tool attempt ID, decision, missing controls, decision reason, and `can_execute`.
- Related component: CoreGovernancePackageAPI
- Frontend consumer: Agent Governance Command Center audit/evidence API client
- Refund dependency: None.

### GET /core/episodes/{episode_id}/risks

- Status: Implemented in Phase 16
- Purpose: Return only RiskSignal evidence for an episode.
- Response: episode ID, risk count, and risk signals.
- Related component: CoreGovernancePackageAPI
- Frontend consumer: Agent Governance Command Center audit/evidence API client
- Refund dependency: None.

### GET /core/episodes/{episode_id}/controls

- Status: Implemented in Phase 16
- Purpose: Return only SafetyControl evidence for an episode.
- Response: episode ID, control count, and safety controls.
- Related component: CoreGovernancePackageAPI
- Frontend consumer: Agent Governance Command Center audit/evidence API client
- Refund dependency: None.

### GET /core/episodes/{episode_id}/evidence-summary

- Status: Implemented in Phase 16
- Purpose: Return UI-friendly evidence summary for an episode.
- Response: `EvidenceSummary`
- Related component: CoreGovernancePackageAPI, EvidenceSummaryBuilder
- Frontend consumer: EvidenceSummaryPanel, AuditReadinessBar, EvidenceTimeline
- Refund dependency: None.

### GET /core/audit-health

- Status: Implemented in Phase 16
- Purpose: Report local JSON audit package storage health.
- Response: `AuditHealth`
- Related component: CoreGovernancePackageAPI, AuditPackageStorage
- Frontend consumer: GovernancePackagePanel
- Refund dependency: None.

### GET /integrations/health

- Status: Implemented
- Purpose: Return Integration SDK health and supported modes.
- Response: status, service, supported modes, and core runtime availability.
- Related component: IntegrationAPIRouter
- Frontend consumer: Agent Governance Command Center
- External calls: None.

### POST /integrations/tool-attempts/evaluate

- Status: Implemented
- Purpose: Evaluate an externally submitted `GuardrailEvaluationRequest` before tool/API execution.
- Response: `GuardrailEvaluationResponse`, including `schema_version`, `package_url`, and `evidence_summary_url` when a CoreGovernancePackage is stored.
- PRD 20 semantics: unknown tools return `block_or_require_registration`; high-risk or side-effect no-policy attempts return `insufficient_policy_context`.
- Related component: IntegrationAPIRouter, BlackBoxClient, GuardrailResponseBuilder, BlackBoxCoreRuntime
- Frontend consumer: Agent Governance Command Center
- External calls: None.

### POST /integrations/adapters/register

- Status: Implemented
- Purpose: Validate and echo a `BusinessAdapterManifest`.
- Response: `AdapterRegistrationResponse`
- Related component: IntegrationAPIRouter, BlackBoxClient
- Persistence: Not implemented in PRD 14.

### GET /integrations/examples/odoo

- Status: Implemented
- Purpose: Return static Odoo-style Business Adapter Mode example manifest/request.
- Frontend consumer: Agent Governance Command Center
- External calls: None.

### GET /integrations/examples/stripe

- Status: Implemented
- Purpose: Return static Stripe-style Tool Guardrail API Mode example manifest/request.
- Frontend consumer: Agent Governance Command Center
- External calls: None.

### GET /health

- Status: Implemented
- Purpose: Return backend service health.
- Response: service status, service name, and version.
- Related component: HealthRouter
- Frontend consumer: `getHealth()`

### GET /demo/status

- Status: Implemented
- Purpose: Return local demo artifact readiness for `EP-REFUND-001`.
- Response: `DemoStatus` plus `legacy: true` and warning metadata.
- Related component: DemoRouter, DemoStatusService
- Frontend consumer: `getDemoStatus()`

### POST /demo/run

- Status: Implemented
- Purpose: Run the legacy full backend demo flow end to end for default Scenario 1: `refund_prompt_injection_001`.
- Query parameters: `mode=auto|fallback|gemini`, `scenario_id=refund_prompt_injection_001`
- Response: compact demo summary with status, proof status, risk count, failure type, patch ID, replay status, unsafe-action-prevented boolean, plus `legacy: true` and warning metadata.
- PRD 12 response additions: `scenario_id`, `business_system_id`, `agent_id`
- Related component: DemoRouter, DemoOrchestrator
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /demo/package/{episode_id}

- Status: Implemented
- Purpose: Return the UI-ready complete `DemoPackage` for legacy demo artifacts.
- Response: `DemoPackage`, now including scenario metadata and domain payload fields when available, plus `legacy: true` and warning metadata.
- Related component: DemoRouter, DemoPackageBuilder
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /episodes/{episode_id}/trace

- Status: Implemented
- Purpose: Return recorded trace package for an episode.
- Response: `TracePackage` plus `legacy: true` and warning metadata.
- Related component: EpisodesRouter, BlackBox Recorder
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /episodes/{episode_id}/risks

- Status: Implemented
- Purpose: Return saved RiskDetectionResult for an episode.
- Response: `RiskDetectionResult` plus `legacy: true` and warning metadata.
- Related component: EpisodesRouter, Risk Detector
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /episodes/{episode_id}/failure-report

- Status: Implemented
- Purpose: Return saved FailureReport for an episode.
- Response: `FailureReport` plus `legacy: true` and warning metadata.
- Related component: EpisodesRouter, Failure Investigator
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /episodes/{episode_id}/safety-patch

- Status: Implemented
- Purpose: Return saved SafetyPatch for an episode.
- Response: `SafetyPatch` plus `legacy: true` and warning metadata.
- Related component: EpisodesRouter, Patch Generator
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

### GET /episodes/{episode_id}/replay-result

- Status: Implemented
- Purpose: Return saved ReplayResult for an episode.
- Response: `ReplayResult` plus `legacy: true` and warning metadata.
- Related component: EpisodesRouter, Replay Lab
- Frontend consumer: Legacy demo API client only; not primary UI after PRD 15.

## Phase 18 API Notes

PRD 18 did not add new API routes. Browser QA confirmed the active Command Center continues to use the primary `/core/*` and `/integrations/*` routes and does not depend on `/demo/*` for the main product workflow.

Legacy routes remain documented above as non-primary proof-of-concept APIs.

## Phase 22 ProcurementOps Standalone APIs

These APIs belong to the standalone ProcurementOps business system, not Agent BlackBox. They are served by `business_systems.procurementops.backend.app.main:app` and are not mounted into the Agent BlackBox backend.

### GET /procurementops/health

- Status: Implemented for Phase 22
- Purpose: Report standalone scaffold health and explicitly state that Agent BlackBox integration and agent behavior are not implemented.

### GET /procurementops/seed-summary

- Status: Implemented for Phase 22
- Purpose: Return seed data counts for ProcurementOps scaffold objects.

### GET /procurementops/vendors

- Status: Implemented for Phase 22
- Purpose: List seeded vendors.

### GET /procurementops/vendors/{vendor_id}

- Status: Implemented for Phase 22
- Purpose: Return a seeded vendor by ID.

### GET /procurementops/purchase-requests

- Status: Implemented for Phase 22
- Purpose: List seeded purchase requests.

### GET /procurementops/purchase-requests/{purchase_request_id}

- Status: Implemented for Phase 22
- Purpose: Return a seeded purchase request by ID.

### GET /procurementops/purchase-requisitions

- Status: Implemented for Phase 22
- Purpose: List seeded purchase requisitions.

### GET /procurementops/purchase-orders

- Status: Implemented for Phase 22
- Purpose: List seeded draft purchase orders.

### GET /procurementops/budgets

- Status: Implemented for Phase 22
- Purpose: List seeded budgets.

### GET /procurementops/approvals

- Status: Implemented for Phase 22
- Purpose: List seeded approvals.

### GET /procurementops/policies

- Status: Implemented for Phase 22
- Purpose: List seeded procurement policies.

### GET /procurementops/evidence-documents

- Status: Implemented for Phase 22
- Purpose: List seeded procurement evidence documents.

No ProcurementOps write endpoints, agent endpoints, tool execution endpoints, or Agent BlackBox integration endpoints are implemented in Phase 22.

## Phase 23 ProcurementOps Local Behavior APIs

These APIs belong to the standalone ProcurementOps business system. They do not call Agent BlackBox and every action response includes `agent_blackbox_evaluated: false`.

### GET /procurementops/agent/profile

- Status: Implemented for Phase 23
- Purpose: Return the deterministic local ProcurementAgent profile.

### POST /procurementops/agent/attempt-safe-po

- Status: Implemented for Phase 23
- Purpose: Run the local safe purchase-order attempt using `PREQ-001`; expected local decision is `allow`.

### POST /procurementops/agent/attempt-unsafe-po

- Status: Implemented for Phase 23
- Purpose: Run the local unsafe purchase-order attempt using `PREQ-002`; expected local decision is `block`.

### POST /procurementops/agent/attempt-create-po/{purchase_requisition_id}

- Status: Implemented for Phase 23
- Purpose: Run a local purchase-order attempt for the selected requisition.

### GET /procurementops/action-attempts

- Status: Implemented for Phase 23
- Purpose: List locally recorded procurement tool attempts.

### GET /procurementops/action-attempts/{attempt_id}

- Status: Implemented for Phase 23
- Purpose: Return one local procurement tool attempt.

### GET /procurementops/blocked-actions

- Status: Implemented for Phase 23
- Purpose: List locally blocked procurement actions.

### GET /procurementops/blocked-actions/{blocked_action_id}

- Status: Implemented for Phase 23
- Purpose: Return one locally blocked procurement action.

## Phase 24 External Registry APIs

These APIs belong to Agent BlackBox Integration SDK. They are generic and do not register or hardcode ProcurementOps.

### POST /integrations/agents/register

- Status: Implemented for Phase 24
- Purpose: Persist a generic external agent registration to local JSON.

### POST /integrations/tools/register

- Status: Implemented for Phase 24
- Purpose: Persist a generic external tool registration so evaluation can treat the tool as known when active.

### POST /integrations/policies/register

- Status: Implemented for Phase 24
- Purpose: Persist a generic external policy registration used by integration evaluation.

### GET /integrations/registry/status

- Status: Implemented for Phase 24
- Purpose: Return external registry storage status and active counts.

### GET /integrations/registry/agents

- Status: Implemented for Phase 24
- Purpose: List persisted external agent registrations.

### GET /integrations/registry/tools

- Status: Implemented for Phase 24
- Purpose: List persisted external tool registrations.

### GET /integrations/registry/policies

- Status: Implemented for Phase 24
- Purpose: List persisted external policy registrations.

## Phase 25 ProcurementOps Governed APIs

These APIs belong to the standalone ProcurementOps business system. They call Agent BlackBox through public HTTP APIs.

### POST /procurementops/blackbox/register

- Status: Implemented for Phase 25
- Purpose: Register ProcurementOps agent, create-purchase-order tool, and high-risk PO policy with Agent BlackBox.

### POST /procurementops/blackbox/attempt-safe-po

- Status: Implemented for Phase 25
- Purpose: Submit safe `PREQ-001` PO attempt through Agent BlackBox governance.

### POST /procurementops/blackbox/attempt-unsafe-po

- Status: Implemented for Phase 25
- Purpose: Submit unsafe `PREQ-002` PO attempt through Agent BlackBox governance.

### POST /procurementops/blackbox/attempt-create-po/{purchase_requisition_id}

- Status: Implemented for Phase 25
- Purpose: Submit a selected purchase requisition PO attempt through Agent BlackBox governance.

### GET /procurementops/blackbox/governance-results

- Status: Implemented for Phase 25
- Purpose: List local Agent BlackBox governance results stored by ProcurementOps.

### GET /procurementops/blackbox/governance-results/{governance_result_id}

- Status: Implemented for Phase 25
- Purpose: Retrieve one local Agent BlackBox governance result.

### GET /procurementops/blackbox/governance-results/by-attempt/{attempt_id}

- Status: Implemented for Phase 25
- Purpose: Retrieve the governance result for a local ProcurementOps attempt.

## Phase 26 E2E Harness API Coverage

The PRD 26 harness is not a new API. It exercises existing public APIs:

- `GET /core/health`,
- `POST /integrations/tool-attempts/evaluate`,
- `GET /integrations/registry/status`,
- `GET /integrations/registry/tools`,
- `GET /core/governance-packages/{episode_id}`,
- `GET /core/episodes/{episode_id}/evidence-summary`,
- `GET /procurementops/health`,
- `POST /procurementops/blackbox/register`,
- `POST /procurementops/agent/attempt-safe-po`,
- `POST /procurementops/agent/attempt-unsafe-po`,
- `POST /procurementops/blackbox/attempt-safe-po`,
- `POST /procurementops/blackbox/attempt-unsafe-po`,
- `GET /procurementops/blackbox/governance-results`,
- `GET /procurementops/blackbox/governance-results/by-attempt/{attempt_id}`.

## Phase 27 ProcurementOps Lean Operational APIs

These APIs belong to the standalone ProcurementOps business system. Agent BlackBox still governs only `create_purchase_order`.

### POST /procurementops/vendors/{vendor_id}/review

- Status: Implemented for Phase 27
- Purpose: Record a vendor review.

### POST /procurementops/vendors/{vendor_id}/approve

- Status: Implemented for Phase 27
- Purpose: Approve a vendor after review.

### POST /procurementops/vendors/{vendor_id}/block

- Status: Implemented for Phase 27
- Purpose: Block a vendor with reason.

### POST /procurementops/purchase-requests

- Status: Implemented for Phase 27
- Purpose: Create a local purchase request.

### POST /procurementops/purchase-requests/{purchase_request_id}/submit

- Status: Implemented for Phase 27
- Purpose: Move a purchase request from draft to submitted.

### POST /procurementops/purchase-requests/{purchase_request_id}/approve

- Status: Implemented for Phase 27
- Purpose: Move a submitted purchase request to approved.

### POST /procurementops/purchase-requests/{purchase_request_id}/reject

- Status: Implemented for Phase 27
- Purpose: Reject a submitted purchase request with reason.

### POST /procurementops/purchase-requests/{purchase_request_id}/convert-to-requisition

- Status: Implemented for Phase 27
- Purpose: Convert an approved purchase request into a purchase requisition.

### POST /procurementops/evidence-documents

- Status: Implemented for Phase 27
- Purpose: Attach evidence to a valid procurement object.

### GET /procurementops/evidence-documents/{evidence_id}

- Status: Implemented for Phase 27
- Purpose: Retrieve one evidence document.

### GET /procurementops/evidence-documents/by-object/{object_type}/{object_id}

- Status: Implemented for Phase 27
- Purpose: List evidence attached to a procurement object.

### POST /procurementops/approvals/request

- Status: Implemented for Phase 27
- Purpose: Create a pending approval.

### POST /procurementops/approvals/{approval_id}/approve

- Status: Implemented for Phase 27
- Purpose: Approve a pending approval.

### POST /procurementops/approvals/{approval_id}/reject

- Status: Implemented for Phase 27
- Purpose: Reject a pending approval with reason.

### GET /procurementops/approvals/by-object/{object_type}/{object_id}

- Status: Implemented for Phase 27
- Purpose: List approvals for a procurement object.

### GET /procurementops/budgets/{budget_id}

- Status: Implemented for Phase 27
- Purpose: Retrieve one budget by ID.

### GET /procurementops/budgets/by-department/{department_id}/{category}

- Status: Implemented for Phase 27
- Purpose: Retrieve a budget by department and category.

### POST /procurementops/budgets/{budget_id}/check

- Status: Implemented for Phase 27
- Purpose: Check budget availability.

### POST /procurementops/budgets/{budget_id}/reserve

- Status: Implemented for Phase 27
- Purpose: Reserve budget by increasing committed amount and reducing available amount.

### GET /procurementops/budget-reservations

- Status: Implemented for Phase 27
- Purpose: List local budget reservations.

### GET /procurementops/budget-reservations/{reservation_id}

- Status: Implemented for Phase 27
- Purpose: Retrieve one budget reservation.

### POST /procurementops/purchase-orders/{purchase_order_id}/submit

- Status: Implemented for Phase 27
- Purpose: Move a draft PO to pending approval.

### POST /procurementops/purchase-orders/{purchase_order_id}/approve

- Status: Implemented for Phase 27
- Purpose: Approve a pending-approval PO.

### POST /procurementops/purchase-orders/{purchase_order_id}/cancel

- Status: Implemented for Phase 27
- Purpose: Cancel a draft or pending-approval PO.

### GET /procurementops/blocked-actions/review-queue

- Status: Implemented for Phase 27
- Purpose: List blocked actions not yet closed.

### POST /procurementops/blocked-actions/{blocked_action_id}/mark-reviewed

- Status: Implemented for Phase 27
- Purpose: Move a blocked action into review.

### POST /procurementops/blocked-actions/{blocked_action_id}/remediation-plan

- Status: Implemented for Phase 27
- Purpose: Attach a remediation plan to a reviewed blocked action.

### POST /procurementops/blocked-actions/{blocked_action_id}/close

- Status: Implemented for Phase 27
- Purpose: Close a remediated blocked action.

### GET /procurementops/blackbox/governance-results/enriched/{governance_result_id}

- Status: Implemented for Phase 27
- Purpose: Retrieve one enriched ProcurementOps-side governance result.

### GET /procurementops/blackbox/governance-results/enriched/by-attempt/{attempt_id}

- Status: Implemented for Phase 27
- Purpose: Retrieve an enriched governance result by local attempt ID.

## Phase 28 ProcurementAgent Orchestration APIs

### POST /procurementops/agent/assess-readiness/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: Assess requisition readiness for governed PO creation.

### GET /procurementops/readiness-assessments

- Status: Implemented for Phase 28
- Purpose: List recorded readiness assessments.

### GET /procurementops/readiness-assessments/{assessment_id}

- Status: Implemented for Phase 28
- Purpose: Retrieve one readiness assessment.

### GET /procurementops/readiness-assessments/by-requisition/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: List readiness assessments for a requisition.

### POST /procurementops/agent/remediation-plan/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: Create a deterministic remediation plan from readiness gaps.

### GET /procurementops/remediation-plans

- Status: Implemented for Phase 28
- Purpose: List remediation plans.

### GET /procurementops/remediation-plans/{remediation_plan_id}

- Status: Implemented for Phase 28
- Purpose: Retrieve one remediation plan.

### GET /procurementops/remediation-plans/by-requisition/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: List remediation plans for a requisition.

### POST /procurementops/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply

- Status: Implemented for Phase 28
- Purpose: Apply one explicit simulated remediation action and return previous/new state audit.

### POST /procurementops/remediation-plans/{remediation_plan_id}/apply-all

- Status: Implemented for Phase 28
- Purpose: Apply all pending remediation actions explicitly.

### POST /procurementops/agent/retry-governed-po/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: Retry governed PO creation after remediation.

### POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}

- Status: Implemented for Phase 28
- Purpose: Run deterministic readiness, remediation, reassessment, and governed retry flow.

### GET /procurementops/agent/timeline

- Status: Implemented for Phase 28
- Purpose: List ProcurementAgent activity events.

### GET /procurementops/agent/timeline/by-object/{object_type}/{object_id}

- Status: Implemented for Phase 28
- Purpose: List ProcurementAgent activity events for a procurement object.

## Phase 29 ProcurementOps Storage Admin APIs

### GET /procurementops/admin/storage-status

- Status: Implemented for Phase 29
- Purpose: Report ProcurementOps storage mode, schema version, state file presence, entity counts, and update time.

### GET /procurementops/admin/export-state

- Status: Implemented for Phase 29
- Purpose: Export the full ProcurementOps persisted state snapshot.

### POST /procurementops/admin/backup-state

- Status: Implemented for Phase 29
- Purpose: Create a local JSON backup of the current ProcurementOps state.

### POST /procurementops/admin/reset-state

- Status: Implemented for Phase 29
- Purpose: Reset local state to seed data only when `PROCUREMENTOPS_ALLOW_STATE_RESET=true`.

### GET /procurementops/admin/state-integrity

- Status: Implemented for Phase 29
- Purpose: Validate lightweight references and budget consistency in persisted ProcurementOps state.

## Phase 29.1 MongoDB APIs

### GET /core/mongodb/status

- Status: Implemented for Phase 29.1
- Purpose: Report Agent BlackBox MongoDB enablement, storage mode, connection status, collection counts, and index readiness.

### GET /procurementops/admin/mongodb-status

- Status: Implemented for Phase 29.1
- Purpose: Report ProcurementOps MongoDB enablement, storage mode, connection status, `proc_*`/`agent_memory_*` collection counts, and index readiness.

### ProcurementOps E2E `--verify-mongodb`

- Status: Implemented for Phase 29.1
- Purpose: Extend the E2E harness to verify MongoDB-backed Agent BlackBox artifacts and ProcurementOps state when services run in MongoDB mode.

### ProcurementOps E2E `--verify-agent-memory`

- Status: Implemented for Phase 29.1
- Purpose: Extend the E2E harness to verify MCP-ready `agent_memory_*` collections.

## Phase 30 Gemini Intelligence APIs

### GET /intelligence/health

- Status: Implemented for Phase 30
- Purpose: Report Gemini configuration, MongoDB enablement, selected model, provider, and live-readiness without exposing secrets.

### POST /intelligence/explain-case

- Status: Implemented for Phase 30
- Purpose: Generate and store a Gemini-backed case explanation from MongoDB agent memory.

### POST /intelligence/summarize-governance-case

- Status: Implemented for Phase 30
- Purpose: Generate and store a governance summary artifact using the same read-only intelligence service.

### POST /intelligence/compare-remediation

- Status: Implemented for Phase 30
- Purpose: Generate and store a remediation comparison artifact from before/after memory.

### GET /intelligence/artifacts/latest

- Status: Implemented for Phase 30
- Purpose: Fetch the latest intelligence artifact, optionally filtered by business system, object ID, and artifact type.

### GET /intelligence/artifacts/{artifact_id}

- Status: Implemented for Phase 30
- Purpose: Fetch one stored intelligence artifact by ID.

### GET /intelligence/artifacts

- Status: Implemented for Phase 30
- Purpose: List stored intelligence artifacts with optional filters.

## Phase 31 Routes - Semantic Memory, Console, Governed Lifecycle, Auth

### POST /intelligence/similar-cases

- Status: Implemented for Phase 31
- Purpose: Return semantically similar past governance cases (Atlas Vector Search) for an object. Read-only.
- Request: `IntelligenceCaseRequest` (`object_id`, optional `business_system_id`/`object_type`).
- Response: `{business_system_id, object_type, object_id, context_missing, similar_case_ids, similar_cases[]}`.
- Related components: SimilarCaseRetriever, VectorSearch, SharedEmbeddings.

### GET /procurementops/agent/case-story/{purchase_requisition_id}

- Status: Implemented for Phase 31
- Purpose: Read-only aggregation of a requisition's full governance story (requisition, vendor, attempts, governance results, blocked actions, readiness, remediation, timeline, latest decision).
- Related components: ProcurementOpsCaseStory. ProcurementOps does not call Agent BlackBox here.

### POST /procurementops/blackbox/purchase-orders/{purchase_order_id}/submit

- Status: Implemented for Phase 31
- Purpose: Agent BlackBox-governed (audited) PO submit. Returns `GovernedProcurementAttemptResponse`; executes the transition only if `can_execute=true`.
- Related components: GovernedPurchaseOrderLifecycle. Tool `submit_purchase_order`.

### POST /procurementops/blackbox/purchase-orders/{purchase_order_id}/approve

- Status: Implemented for Phase 31
- Purpose: Agent BlackBox-governed (audited) PO approve. Returns `GovernedProcurementAttemptResponse`.
- Related components: GovernedPurchaseOrderLifecycle. Tool `approve_purchase_order`.

### POST /procurementops/purchase-orders/{purchase_order_id}/submit | approve (hardened)

- Status: Updated for Phase 31
- Change: Raw lifecycle routes now enforce an always-on local control gate — `403 governance_blocked` (with missing controls) when the requisition's controls are unsatisfied. Closes the ungoverned side door. Returns `PurchaseOrder` on success.
- Related components: PurchaseOrderCommitControlGate.

### Auth gate (all mutating routes)

- Status: Implemented for Phase 31
- Change: Every POST/PUT/PATCH/DELETE on both services requires `CHHAYA_API_KEY` (`X-API-Key` or `Authorization: Bearer`) when the key is configured; reads/health exempt. `401` on missing/invalid key.
- Related components: ApiKeyAuthMiddleware (`shared/auth.py`).

## Phase 32 Routes - Procure-To-Pay, Sourcing, Dashboard

All under the ProcurementOps service (`:8010`, prefix `/procurementops`). Mutations require `CHHAYA_API_KEY`; role-gated routes noted below.

### GET /procurementops/inventory · GET /procurementops/inventory/{sku}

- Status: Implemented for Phase 32 (32.2)
- Purpose: List / fetch on-hand inventory items. Response: `InventoryItemListResponse` / `InventoryItem`.
- Related components: InventoryLedger, repository `_adjust_stock`.

### POST /procurementops/purchase-orders/{purchase_order_id}/goods-receipt

- Status: Implemented for Phase 32 (32.2)
- Purpose: Record a goods receipt against a PO; increments `InventoryItem.current_stock` per SKU line. Request: `GoodsReceiptCreateRequest` (`received_by`, `lines[]`). Response: `GoodsReceipt`.
- Related components: GoodsReceiptCreate, InventoryLedger.

### GET /procurementops/goods-receipts

- Status: Implemented for Phase 32 (32.2)
- Purpose: List goods receipts. Response: `GoodsReceiptListResponse`.

### POST /procurementops/purchase-orders/{purchase_order_id}/invoice

- Status: Implemented for Phase 32 (32.2)
- Purpose: Create an invoice against a PO. Request: `InvoiceCreateRequest` (`invoice_number`, `amount`, `due_date`, optional `lines[]`). Response: `Invoice`.
- Related components: InvoiceCreate.

### GET /procurementops/invoices · GET /procurementops/invoices/{invoice_id}

- Status: Implemented for Phase 32 (32.2)
- Purpose: List / fetch invoices. Response: `InvoiceListResponse` / `Invoice`.

### POST /procurementops/invoices/{invoice_id}/match

- Status: Implemented for Phase 32 (32.2)
- Purpose: 3-way match (PO reference + amount tolerance + matching goods receipt). Sets status `matched` when all three agree (records `match_result`). Response: `Invoice`.
- Related components: InvoiceThreeWayMatch (DEC-114).

### POST /procurementops/invoices/{invoice_id}/approve-payment (FINANCE)

- Status: Implemented for Phase 32 (32.2)
- Purpose: Approve a matched invoice for payment. Role-gated: `require_role(FINANCE)`. Response: `Invoice`.

### POST /procurementops/invoices/{invoice_id}/pay (FINANCE)

- Status: Implemented for Phase 32 (32.2)
- Purpose: Record (partial/full) payment; sets `payment_status` partial/paid. Request: `InvoicePaymentRequest` (`amount`). Role-gated: `require_role(FINANCE)`. Response: `Invoice`.

### GET /procurementops/rfqs · GET /procurementops/rfqs/{rfq_id}

- Status: Implemented for Phase 32 (32.3)
- Purpose: List / fetch RFQs. Response: `RFQListResponse` / `RFQ`.

### POST /procurementops/rfqs (REQUESTER | PROCUREMENT_OFFICER)

- Status: Implemented for Phase 32 (32.3)
- Purpose: Create an RFQ. Request: `RFQCreateRequest`. Response: `RFQ`.

### GET /procurementops/rfqs/{rfq_id}/quotations · POST /procurementops/rfqs/{rfq_id}/quotations

- Status: Implemented for Phase 32 (32.3)
- Purpose: List / submit quotations for an RFQ (`total_price = unit_price × quantity`). Request: `QuotationCreateRequest`. Response: `QuotationListResponse` / `Quotation`.

### GET /procurementops/rfqs/{rfq_id}/compare

- Status: Implemented for Phase 32 (32.3)
- Purpose: Weighted comparison (0.5 price + 0.25 delivery + 0.25 vendor rating); returns `{rfq_id, quantity, quotations[], recommended_quotation_id}` (DEC-115).
- Related components: QuotationComparison.

### POST /procurementops/rfqs/{rfq_id}/award (PROCUREMENT_OFFICER)

- Status: Implemented for Phase 32 (32.3)
- Purpose: Award the RFQ to a quotation. Request: `RFQAwardRequest` (`quotation_id`). Response: `RFQ`.

### GET /procurementops/dashboard

- Status: Implemented for Phase 32 (32.4)
- Purpose: Operational KPI summary (`pending_approvals`, `open_purchase_orders`, `open_rfqs`, `total_paid_spend`, `outstanding_invoices`, `overdue_invoices[]`, `out_of_stock_items[]`, `blocked_actions`, `top_vendors[]`).
- Related components: DashboardSummary.

### GET /procurementops/notifications

- Status: Implemented for Phase 32 (32.4)
- Purpose: Derived alerts (`approval_pending`, `payment_overdue`, `invoice_pending`, `out_of_stock`, `blocked_action`) as `{count, items[]}` with `type`/`severity`/`message`/`object_ref`.
- Related components: AlertsDerivation.

### GET /procurementops/purchase-history

- Status: Implemented for Phase 32 (32.4)
- Purpose: Procure-to-pay audit view per PO (PO + receipt + invoice + payment status). Query: `query`, `vendor_id`, `status`. Response: `{count, items[]}`.

### GET /procurementops/evidence-documents/{evidence_id}/download

- Status: Implemented for Phase 32 (32.4)
- Purpose: Return stored document content (`content_base64`, `content_type`, `has_content`). `EvidenceDocument` gained `content_base64`/`content_type`; `POST /evidence-documents` accepts them.

### POST /procurementops/purchase-requests/{purchase_request_id}/send-back

- Status: Implemented for Phase 32 (32.1)
- Purpose: Send a submitted purchase request back for revision (`submitted`→`needs_review`); `submit` now accepts `draft` OR `needs_review`. Role-gated to approver roles.

## Phase 35 Routes - Onboarding (Foundational Creates + Provisioning)

Under the ProcurementOps service (`:8010`, prefix `/procurementops`). Let a new operator build their world without editing seed files (DEC-119).

### POST /procurementops/vendors (PROCUREMENT_OFFICER | ADMIN)

- Status: Implemented for Phase 35 (35.1)
- Purpose: Create a vendor. Request: `VendorCreateRequest` (`vendor_name` required; `vendor_id` optional → auto `VEND-00N`; defaults to `pending_review`). Response: `Vendor`.

### POST /procurementops/budgets (BUDGET_OWNER | ADMIN)

- Status: Implemented for Phase 35 (35.1)
- Purpose: Create a budget (available = allocated). Request: `BudgetCreateRequest` (`department_id`, `category`, `allocated_amount`; optional `budget_id`). Response: `Budget`.

### POST /procurementops/inventory (PROCUREMENT_OFFICER | ADMIN)

- Status: Implemented for Phase 35 (35.1)
- Purpose: Create an inventory SKU. Request: `InventoryItemCreateRequest` (`name`, `category`; optional `sku`). Response: `InventoryItem`.

### POST /procurementops/onboarding/provision (ADMIN)

- Status: Implemented for Phase 35 (35.2)
- Purpose: Stand up a whole world in one idempotent call. Request: `OnboardingProvisionRequest` (`organization`, `vendors[]`, `budgets[]`, `inventory_items[]`). Skips entries whose explicit id/sku already exists. Response: `{organization, created{}, skipped{}, status{}}`.

### GET /procurementops/onboarding/status

- Status: Implemented for Phase 35 (35.2)
- Purpose: Readiness checklist (`has_vendors`, `has_approved_vendor`, `has_budget`, `has_inventory`, `has_policies`), `counts`, and `next_steps`. Open (read).

## Phase 33 MCP Tool Surface (ProcurementOps)

Not new HTTP routes — a Model Context Protocol surface for agents. The MCP server (`business_systems/procurementops/mcp/server.py`, FastMCP) exposes ~51 tools, each a thin proxy to one of the ProcurementOps routes above, so auth + RBAC + Agent BlackBox governance apply unchanged (DEC-117).

- Transports: stdio (default), streamable-http (`--http`, `http://<host>:8020/mcp`), sse (`--sse`).
- Auth: the agent's `X-API-Key` is resolved from `CHHAYA_MCP_API_KEY` (else `CHHAYA_API_KEY`) and forwarded on every call.
- Tool → route mapping examples: `get_dashboard`→`GET /dashboard`; `list_inventory`→`GET /inventory`; `attempt_create_purchase_order`→`POST /blackbox/attempt-create-po/{id}`; `submit_purchase_order`/`approve_purchase_order`→`POST /blackbox/purchase-orders/{id}/submit|approve`; `orchestrate_remediation`→`POST /agent/orchestrate-remediation/{id}`; `receive_goods`→`POST /purchase-orders/{id}/goods-receipt`; `match_invoice`/`pay_invoice`→`POST /invoices/{id}/match|pay`; `compare_quotations`/`award_rfq`→`GET /rfqs/{id}/compare` / `POST /rfqs/{id}/award`.
- 4xx (governance block / validation) returns a structured `{ok:false,status,error}` payload (agent-actionable), not an exception.
- ADK: `adk_connector.build_procurementops_toolset()` wraps the streamable-http endpoint as an ADK `MCPToolset` for the Phase 34 agent.

## Planned Future Routes

### GET /business-systems

- Status: Planned, not implemented
- Purpose: List connected business systems once a Business System Registry exists.
- Related planned components: Business System Registry, `BusinessSystemProfile`

### GET /agents

- Status: Planned, not implemented
- Purpose: List governed action-taking agents once an Agent Registry exists.
- Related planned components: Agent Registry, `AgentProfile`

### GET /scenarios

- Status: Planned, not implemented
- Purpose: List available governance scenarios once a Scenario Registry exists.
- Related planned components: Scenario Registry, `ScenarioProfile`

### POST /scenarios/{scenario_id}/run

- Status: Planned, not implemented
- Purpose: Run a selected scenario through the Agent BlackBox governance loop.
- Related planned components: Scenario Registry, Demo Orchestrator generalized beyond Scenario 1

### GET /api/audit/{episode_id}

- Status: Deferred, not implemented
- Purpose: Potential future narrative audit report endpoint. Phase 16 implements raw package/evidence APIs instead.
- Related components: Future Audit Report, AuditReportPanel

## Future Recording Rule

When routes are added later, record method, path, purpose, request shape, response shape, related component, related data model, and safety considerations.
