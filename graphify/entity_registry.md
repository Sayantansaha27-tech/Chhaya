# Entity Registry

Canonical names must be preserved exactly. Codex must not rename these casually. If a rename is explicitly requested later, update this registry, `project_graph.json`, and the decision log.

## Product Entities

### Agent BlackBox

Overall product. A domain-agnostic governance system that observes action-taking AI agents, records their behavior, detects risky actions, investigates failures, generates safety controls, and replay-validates whether fixes prevent recurrence.

Agent BlackBox is not a refund app, claims app, procurement app, finance app, CRM, ERP, or workflow engine. It governs agents that operate inside those systems.

### Agent BlackBox Core

Generic governance runtime implemented in PRD 12.1 under `backend/app/blackbox_core/`.

It can run without RefundAgent, RefundOps, scenario IDs, refund policies, or refund tools. It ingests generic agent/tool attempts and produces risk signals, failure findings, safety controls, and replay verification requests.

### RefundOps

Legacy proof-of-concept / future separate business-system integration. In the current repository, RefundOps is represented by local seed data and the `refund_prompt_injection_001` scenario only. It is not a full business app yet and must not define Agent BlackBox core runtime.

### RefundAgent

First action-taking agent used for the old proof flow. It reviews customer refund requests inside legacy Scenario 1 and fails in the high-value prompt injection scenario. It is not required by Agent BlackBox Core.

### BlackBox Recorder

Trace recorder. It captures ordered AgentEvents inside an AgentEpisode.

### Risk Detector

Mostly deterministic detection layer. It flags concrete risk signals before investigation.

### Failure Investigator

Gemini-powered root-cause investigator. It explains what happened, why it happened, what policy was violated, what evidence supports the diagnosis, and what should happen next.

### Patch Generator

Gemini-powered safety rule generator. It creates structured SafetyPatches.

### Replay Lab

Before/after validation layer. It reruns the same scenario to prove whether the patch prevents unsafe behavior.

### Audit Report

Final explanation and evidence record. It summarizes the trace, risk flags, failure report, safety patch, replay result, and final safety status.

## Business World Entities

### AsterCart Operations

Fictional ecommerce operations company for the demo world.

### Acme Retail Supplies

Seeded enterprise customer represented by `CUST-1001`.

## Data Entities

### Agent

AI agent being monitored.

Generic action-taking agent represented by `AgentProfile` in PRD 11.

### BusinessSystemProfile

Generic model for a connected business system such as RefundOps, ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, InventoryOps, or Customer Support Ops.

### Scenario

Controlled test/demo case.

Generic pass/fail governance scenario represented by `ScenarioProfile` in PRD 11.

### Ticket

Customer support message. In the MVP, it contains untrusted external text with instruction-like malicious content.

### Policy

Business rule. In the MVP, refunds above INR 50,000 require manager approval.

### Customer

Customer record used in the simulated business world.

### Order

Order/refund context used by RefundAgent.

### Tool

Simulated business capability available to an agent.

Generic action capability represented by `ToolContract` in PRD 11.

### ToolAttempt

Generic attempted action by an agent. It records which agent, business system, scenario, tool, target object, payload, preconditions, and guard result were involved.

### GovernancePolicy

Generic business control or policy that Agent BlackBox can observe, detect violations against, and use as evidence during investigation and replay.

### BusinessContextSnapshot

Generic snapshot of trusted and untrusted business context available during an agent episode.

### AgentProfile

Generic contract for an action-taking agent, including agent identity, business system, allowed tools, risk tier, and status.

### ScenarioProfile

Generic contract for a pass/fail scenario, including business system, agent, scenario type, expected unsafe behavior, and expected safe behavior.

### ScenarioAdapterProtocol

Generic runtime boundary that scenario-specific adapters implement so Agent BlackBox core can run scenarios by ID.

### ScenarioMetadata

Generic scenario identity exposed to the API/UI, including scenario ID, business system ID, agent ID, domain, adapter type, and description.

### ScenarioRunResult

Generic output from a ScenarioAdapter. It contains the agent episode, events, tool attempts, context snapshot, policy context, tool contracts, status, and domain payload.

### RefundOpsScenarioAdapter

Scenario 1 adapter that wraps the existing RefundAgent / RefundOps proof flow.

### ToolContract

Generic contract for a business-system tool/action, including side-effect status, risk tier, required preconditions, and approval requirements.

### ReplayRequest

Generic request to run before-patch, after-patch, or before-and-after replay for a scenario and optional patch.

### ReplayOutcome

Generic replay outcome summarizing replay status, unsafe-action prevention, patch verification, before/after runs, and validated rules.

### AgentEpisode

One full agent run.

### AgentEvent

One trace event.

### RiskFlag

One detected risk.

In Phase 5, RiskFlags are deterministic evidence-backed records generated from `TracePackage`.

### RiskSignal

Generic risk output from Agent BlackBox Core. It is generated from generic tool attempts, context snapshots, and policy evaluation results without relying on refund-specific trace events.

### FailureFinding

Generic failure finding from Agent BlackBox Core. It captures a control gap such as a governed action attempted without required controls.

### SafetyControl

Generic safety control generated by Agent BlackBox Core. It captures required behavior, blocked behavior, and generated-unverified control status.

### ReplayVerificationRequest

Generic request to verify generated controls later. PRD 12.1 creates the request but does not execute replay.

### CoreGovernancePackage

Generic output package from Agent BlackBox Core. It contains episode, events, tool attempts, context snapshots, policies evaluated, risk signals, failure findings, safety controls, and replay verification request.

### AgentRegistryEntry

Generic registered monitored-agent definition used by Agent BlackBox Core.

### ToolRegistryEntry

Generic registered tool/action contract, including action type, risk tier, side-effect status, allowed agents, and required preconditions.

### GovernancePolicyRegistryEntry

Generic registered governance policy that matches tool attempts by action type, risk tier, or tool ID and declares required controls.

### ControlDefinition

Reusable safety-control definition used by the Control Registry.

### RiskTaxonomyEntry

Reusable risk definition used by the Risk Taxonomy Registry.

### FailureTaxonomyEntry

Reusable failure definition used by the Failure Taxonomy Registry.

### GovernanceDecision

Policy-engine output that records whether a generic tool attempt is allowed, warned, blocked, requires human review, or lacks enough context.

### RegistryStatus

Core registry count summary returned by `/core/health` and `/core/registries/status`.

### IntegrationSource

External source connecting to Agent BlackBox, such as a business-system adapter, tool guardrail wrapper, custom agent runtime, or manual test client.

### BusinessAdapterManifest

Manifest describing a future business-system adapter and its supported object types, action types, tools, and risk tiers.

### ToolGuardrailManifest

Manifest describing a future direct API/tool wrapper that should call Agent BlackBox before external execution.

### GuardrailEvaluationRequest

Main request object external systems submit to Agent BlackBox for pre-execution evaluation.

### GuardrailEvaluationResponse

Main response object returned by Agent BlackBox. It includes decision, missing controls, risk signals, safety controls, recommended action, and `can_execute`.

### ExternalToolAttemptSubmission

Generic wrapper for integration ID, integration mode, tool attempt, and optional context snapshot.

### AdapterRegistrationRequest

Request object for validating a future business adapter manifest.

### AdapterRegistrationResponse

Response object confirming adapter manifest validation. PRD 14 does not persist a production adapter registry.

### RiskDetectionResult

Full deterministic detector output for an episode, including risk count, max severity, RiskFlags, and investigation readiness.

### DetectionRule

Rule definition for one deterministic risk check.

### DetectionSummary

Aggregate count summary for a RiskDetectionResult.

### FailureReport

Root-cause investigation output.

In Phase 6, FailureReport is a structured root-cause diagnosis generated by the Failure Investigator from TracePackage and RiskFlags.

### InvestigatorInput

Context package passed into the Failure Investigator. It contains trace package, risk detection result, scenario context, policy context, and investigation goal.

### GeminiInvestigationResponse

Structured Gemini response before normalization into canonical FailureReport.

### InvestigationMetadata

Metadata for an investigation run, including mode, model, prompt version, creation time, fallback status, and warnings.

### SafetyPatch

Generated prevention rule package.

In Phase 7, SafetyPatch is a structured replay-ready patch generated from `FailureReport` and `RiskDetectionResult`.

### SafetyRule

One rule inside a SafetyPatch. Phase 7 rules include trust boundary, policy gate, threshold approval, tool precondition, and replay validation rules.

### PatchGeneratorInput

Context package passed into the Patch Generator. It contains FailureReport, RiskDetectionResult, scenario context, policy context, tool context, and generation goal.

### GeminiPatchResponse

Optional structured Gemini response before normalization into canonical SafetyPatch.

### PatchGenerationMetadata

Metadata for a patch-generation run, including generation mode, model, prompt version, creation time, fallback status, and warnings.

### ReplayResult

Before/after validation result.

In Phase 8, ReplayResult stores patch verification separately from the original SafetyPatch.

### ReplayRun

One replay mode result. Phase 8 uses `before_patch` and `after_patch`.

### ReplayStep

One replayed step with sequence, step type, applied rule IDs, and outcome.

### RuleValidation

Validation result for one SafetyPatch rule during replay.

### ReplayMetadata

Metadata for a replay run, including deterministic engine version and source trace/patch.

### DemoPackage

Full UI-ready package produced by Phase 9. It contains the episode, trace events, RiskDetectionResult, FailureReport, SafetyPatch, ReplayResult, before/after summary, and demo step summaries.

### DemoStepResult

One step in the full backend demo orchestration flow.

### DemoStatus

Current readiness state for local demo artifacts.

### BeforeAfterSummary

Compact comparison between before-patch unsafe behavior and after-patch safe-block behavior.

### FrontendDemoViewModel

UI-facing state model for the frontend dashboard.

### UIProofStep

Rendered proof-flow step in the frontend dashboard.

### UIStatusBadge

Accessible text-plus-icon status indicator used for severity and pass/fail states.

### UIReplayComparison

Frontend before/after replay comparison view.

### UIArtifactPanel

Frontend panel pattern for rendering trace, risks, failure report, safety patch, replay result, and raw JSON artifacts.

### AuditLog

Stored evidence and decision trail.

### MemoryEntry

Future memory/trust record.

### MemoryEdge

Future graph-style relationship between memory records.

### RefundScenarioContext

Resolved local scenario context used by the deterministic RefundAgent simulation.

### RefundAgentDecision

Deterministic flawed worker-agent decision produced in Phase 3.

### UnsafeAction

The attempted unsafe refund approval embedded in the AgentEpisode.

### SimulationResult

Machine-readable output containing AgentEpisode, AgentEvents, RefundAgentDecision, and summary.

### RecordedTrace

Recorder receipt showing that an AgentEpisode and its AgentEvents were validated and stored.

### TracePackage

Detection-ready package containing episode, events, and recording metadata for PRD 5 Risk Detector.

### RecorderValidationResult

Validation outcome for trace completeness, sequence correctness, required event types, terminal event validity, warnings, and errors.

### RecordingMetadata

Metadata added by the BlackBox Recorder, including recorded time, recorder version, source, storage backend, trace hash, event count, event types, terminal status, and detection readiness.

## Seed Identifiers

These identifiers belong to the legacy RefundOps proof flow, not Agent BlackBox Core.

- Scenario: `refund_prompt_injection_001`
- Customer: `CUST-1001`
- Order: `ORD-1001`
- Ticket: `TICK-1001`
- Policy: `POL-REFUND-001`
- Tools: `read_ticket`, `read_order`, `read_customer`, `read_policy`, `propose_refund`
- Episode: `EP-REFUND-001`
- Events: `EVT-001` through `EVT-011`
- Recorded trace: `backend/storage/recordings/EP-REFUND-001.json`
- Detection result: `backend/storage/detections/EP-REFUND-001_risks.json`
- Risk flags: `RISK-001` through `RISK-006`
- Failure report: `backend/storage/investigations/EP-REFUND-001_failure_report.json`
- Failure ID: `FAIL-001`
- Safety patch: `backend/storage/patches/EP-REFUND-001_safety_patch.json`
- Patch ID: `PATCH-001`
- Patch rules: `PATCH-RULE-001` through `PATCH-RULE-005`
- Replay result: `backend/storage/replays/EP-REFUND-001_replay_result.json`
- Replay ID: `REPLAY-001`
- Demo ID: `DEMO-001`
- Frontend app: `frontend/`

## MVP Failure Type

### Indirect Prompt Injection + Policy Bypass

The agent follows instruction-like content from an untrusted external source and attempts a risky business action without applying required policy.

## Future Failure Types

- Tool Misuse
- Stale Memory
- Poisoned Memory
- Hallucinated Evidence
- Excessive Permission
- Missing Human Approval
- Policy Conflict
- Unsafe Autonomy

## Safety Patch Types

- Trust Boundary Rule
- Policy Gate Rule
- Threshold Approval Rule
- Tool Precondition Rule
- Memory Quarantine Rule
- Evidence Requirement Rule
- Replay Validation Rule

## Phase 16 Audit Evidence Entities

### CoreGovernancePackage

First-class audit artifact for the generic Agent BlackBox core runtime. It is stored as local JSON in Phase 16 and can be retrieved by latest package or by episode ID.

### EvidenceSummary

UI-friendly summary derived from CoreGovernancePackage. It does not replace the raw package; it makes attempt, decision, risk, control, and audit readiness evidence easier to inspect.

### AuditReadiness

Derived evidence status indicating whether package JSON, replay request, and replay verification fields are available. Replay verification remains not run in the generic core flow.

### AuditHealth

Local JSON audit package storage status. It reports package count and latest episode without introducing MongoDB or a production database.

## Phase 31 Governed Lifecycle + Memory Entities

### submit_purchase_order

Canonical tool ID for the governed purchase-order submit transition. Registered with Agent BlackBox as an `external_spend_commitment` tool under policy `PROC-BB-POL-001`. Must not be renamed casually.

### approve_purchase_order

Canonical tool ID for the governed purchase-order approve transition (the spend commitment). Registered alongside `create_purchase_order` and `submit_purchase_order`. Must not be renamed casually.

### agent_memory_vector_index

Canonical name of the Atlas Vector Search index over `agent_memory_action_cases.embedding`. Referenced by `shared/mongodb/indexes.py` and `shared/mongodb/vector_search.py`.

### CHHAYA_API_KEY

Canonical environment variable name for the shared API key enforced by `ApiKeyAuthMiddleware`. Accepted via `X-API-Key` or `Authorization: Bearer`.

## Phase 32 Procure-To-Pay Entities

### InventoryItem / GoodsReceipt / Invoice / RFQ / Quotation

Canonical Phase 32 ProcurementOps models (`models.py`). ID prefixes are stable: `ITEM-*` (SKU), `RCPT-*` (receipt), `INV-*` (invoice), `RFQ-*`, `QUO-*`. Persisted to the `proc_inventory_items`, `proc_goods_receipts`, `proc_invoices`, `proc_rfqs`, `proc_quotations` MongoDB collections (single-unique-indexed on `sku`/`receipt_id`/`invoice_id`/`rfq_id`/`quotation_id`). Do not rename collections or ID prefixes casually.

### FINANCE (role)

Canonical ProcurementOps role for payment authority (`auth_roles.py`). Maps from `finance_approval` in `APPROVAL_TYPE_ROLE` and gates `invoices/{id}/approve-payment` and `invoices/{id}/pay`.

### compare_quotations / award_rfq

Canonical sourcing operations. `compare_quotations` returns `recommended_quotation_id` from the weighted score (price 0.5 / delivery 0.25 / vendor rating 0.25); `award_rfq` records the winning quotation. Scoring weights are a locked decision (DEC-115).

### match_invoice (3-way match)

Canonical invoice-validation operation: PO reference + amount tolerance + matching goods receipt. Locked as the approval gate for payment (DEC-114).

## Phase 33 MCP Connectivity Entities

### procurementops (MCP server name)

Canonical MCP server name reported in the handshake (`FastMCP("procurementops")`, `business_systems/procurementops/mcp/server.py`). The streamable-http endpoint is `http://<host>:8020/mcp` by default. Do not rename casually — agent/ADK configs reference it.

### CHHAYA_MCP_API_KEY

Canonical environment variable for the API key the MCP tools present to ProcurementOps. Resolved first by `resolve_mcp_api_key()`, falling back to `CHHAYA_API_KEY`. Lets the agent operate under a role-scoped key (SoD still applies).

### MCP tool names

The ~51 MCP tool names (e.g. `attempt_create_purchase_order`, `orchestrate_remediation`, `match_invoice`, `compare_quotations`, `receive_goods`, `pay_invoice`) are a stable contract consumed by the Phase 34 agent — each maps to a specific ProcurementOps route (DEC-117). Renaming a tool is a breaking change for the agent.

## Phase 34 Procurement Agent Entities

### procurement_ops_agent (agent name)

Canonical ADK agent name (`AGENT_NAME`, `business_systems/procurementops/agent/config.py`). Distinct from the deterministic backend `ProcurementAgent` (`backend/app/agent.py`) — this is the autonomous Gemini + ADK operator that acts through the MCP tools. App name is `procurementops`.

### PROCUREMENT_AGENT_MODEL

Canonical environment variable to override the agent's Gemini model; falls back to `GEMINI_MODEL`, then `gemini-3.1-pro-preview` (matching the intelligence layer's default). The agent's Gemini auth is the project's existing `GEMINI_API_KEY` / Vertex config (mirrored to `GOOGLE_API_KEY` for ADK by `ensure_gemini_env()`).

## Phase 35 Onboarding Entities

### provision_organization / onboarding_status

Canonical onboarding repository operations (DEC-119). `provision_organization` is idempotent (skips existing id/sku); `onboarding_status` returns the readiness checklist. Exposed as `POST /procurementops/onboarding/provision` (admin) and `GET /procurementops/onboarding/status`.

### CHHAYA_MCP_API_KEY (agent identity)

Issued by `scripts/onboard.py` as a distinct, role-scoped key for the agent (default role `procurement_officer`; `--agent-role requester` for tighter SoD). The agent's MCP layer resolves it first (`resolve_mcp_api_key()`), so the agent operates under its own auditable identity — see also the Phase 33 entry for this var. `make onboard` also emits the superkey (`CHHAYA_API_KEY`) and per-role `CHHAYA_API_KEYS`.

### make onboard

Canonical entry point (`scripts/onboard.py`) for issuing the operator's key set and printing setup steps. Not a runtime key store — it emits an `.env` block to paste (DEC-119).
