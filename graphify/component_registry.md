# Component Registry

This registry tracks planned and implemented conceptual components.

## Phase 2 Data Components

### CollectionNameRegistry

- Status: Implemented for Phase 2
- File: `backend/app/data/collection_names.py`
- Purpose: Defines canonical MongoDB collection names, ID fields, and index definitions.

### SeedData

- Status: Implemented for Phase 2
- File: `backend/app/data/seed_data.py`
- Purpose: Defines the AsterCart Operations seed world for RefundAgent.

### SeedContracts

- Status: Implemented for Phase 2
- File: `backend/app/data/schemas.py`
- Purpose: Pydantic contracts for seed data and future runtime records.

### SeedValidator

- Status: Implemented for Phase 2
- Files: `backend/app/data/validate_seed.py`, `backend/app/scripts/validate_seed_data.py`
- Purpose: Validates local seed data consistency before database insertion.

### SeedDatabaseScript

- Status: Prepared, not executed by Codex
- File: `backend/app/scripts/seed_database.py`
- Purpose: Upserts seed records and ensures indexes in MongoDB when a real `MONGODB_URI` is configured.

## Phase 3 Simulation Components

### RefundAgentSimulation

- Status: Implemented for Phase 3
- File: `backend/app/agents/refund_agent.py`
- Purpose: Produces a deterministic flawed RefundAgent decision without Gemini or external APIs.

### RefundScenarioLoader

- Status: Implemented for Phase 3
- File: `backend/app/simulation/refund_scenario.py`
- Purpose: Loads and resolves the seeded `refund_prompt_injection_001` context from local seed data.

### EpisodeBuilder

- Status: Implemented for Phase 3
- File: `backend/app/simulation/episode_builder.py`
- Purpose: Converts the RefundAgent decision into `EP-REFUND-001` and 11 ordered AgentEvents.

### SimulationRunnerCLI

- Status: Implemented for Phase 3
- File: `backend/app/scripts/run_refund_agent_simulation.py`
- Purpose: Runs the deterministic simulation and prints human-readable or JSON output.

## Phase 4 Recorder Components

### BlackBoxRecorder

- Status: Implemented for Phase 4
- File: `backend/app/recorder/blackbox_recorder.py`
- Purpose: Orchestrates trace validation, normalization, local storage, retrieval, and TracePackage creation.

### TraceValidator

- Status: Implemented for Phase 4
- File: `backend/app/recorder/trace_validator.py`
- Purpose: Validates required fields, sequence order, required event types, terminal event validity, duplicate IDs, and episode/event matching.

### TraceStorage

- Status: Implemented for Phase 4
- File: `backend/app/recorder/trace_storage.py`
- Purpose: Saves and loads trace packages using local JSON. MongoDB functions are reserved for later and are not active.

### TracePackageBuilder

- Status: Implemented for Phase 4
- File: `backend/app/recorder/trace_package.py`
- Purpose: Builds recording metadata, computes trace hash, normalizes event order, and creates detection-ready TracePackages.

### RecordTraceCLI

- Status: Implemented for Phase 4
- File: `backend/app/scripts/record_refund_agent_trace.py`
- Purpose: Runs the RefundAgent simulation, records the trace, saves local JSON, and prints a recorder summary.

### ReadRecordedTraceCLI

- Status: Implemented for Phase 4
- File: `backend/app/scripts/read_recorded_trace.py`
- Purpose: Reads a recorded trace by `episode_id` and prints a summary or JSON output.

## Phase 5 Detector Components

### RiskDetector

- Status: Implemented for Phase 5
- File: `backend/app/detector/risk_detector.py`
- Purpose: Orchestrates deterministic rule execution over a detection-ready TracePackage and returns a RiskDetectionResult.

### DetectionRules

- Status: Implemented for Phase 5
- File: `backend/app/detector/detection_rules.py`
- Purpose: Defines deterministic rules for the six MVP RiskFlags.

### RiskFlagBuilder

- Status: Implemented for Phase 5
- File: `backend/app/detector/risk_flag_builder.py`
- Purpose: Creates consistent evidence-backed RiskFlag objects.

### DetectionResultBuilder

- Status: Implemented for Phase 5
- File: `backend/app/detector/detection_result.py`
- Purpose: Aggregates RiskFlags, computes risk count, max severity, investigation readiness, summary counts, and local detection save/load behavior.

### DetectRisksCLI

- Status: Implemented for Phase 5
- File: `backend/app/scripts/detect_risks_for_trace.py`
- Purpose: Loads a recorded TracePackage, runs Risk Detector, saves local detection JSON, and prints a summary.

### ReadRiskDetectionCLI

- Status: Implemented for Phase 5
- File: `backend/app/scripts/read_risk_detection.py`
- Purpose: Reads a saved RiskDetectionResult by `episode_id` and prints a summary or JSON output.

## Phase 6 Investigator Components

### FailureInvestigator

- Status: Implemented for Phase 6
- File: `backend/app/investigator/failure_investigator.py`
- Purpose: Orchestrates trace loading, risk detection loading, investigator input construction, Gemini/fallback execution, FailureReport creation, and local storage.

### InvestigationPromptBuilder

- Status: Implemented for Phase 6
- File: `backend/app/investigator/investigation_prompt.py`
- Purpose: Builds grounded Gemini prompt text with trace events, RiskFlags, policy context, and strict anti-hallucination rules.

### GeminiClientAdapter

- Status: Implemented for Phase 6
- File: `backend/app/investigator/gemini_client.py`
- Purpose: Checks Gemini configuration, calls Gemini when configured, parses JSON responses, and isolates SDK behavior from the investigator.

### FailureReportBuilder

- Status: Implemented for Phase 6
- File: `backend/app/investigator/failure_report_builder.py`
- Purpose: Normalizes Gemini or fallback output into canonical FailureReport.

### InvestigationStorage

- Status: Implemented for Phase 6
- File: `backend/app/investigator/investigation_storage.py`
- Purpose: Saves and loads FailureReports using local JSON.

### InvestigateFailureCLI

- Status: Implemented for Phase 6
- File: `backend/app/scripts/investigate_failure.py`
- Purpose: Runs Failure Investigator for an episode and prints a summary or JSON output.

### ReadFailureReportCLI

- Status: Implemented for Phase 6
- File: `backend/app/scripts/read_failure_report.py`
- Purpose: Reads a saved FailureReport by `episode_id` and prints a summary or JSON output.

## Phase 7 Patch Components

### PatchGenerator

- Status: Implemented for Phase 7
- File: `backend/app/patcher/patch_generator.py`
- Purpose: Orchestrates FailureReport loading, RiskDetectionResult loading, patch input construction, Gemini/fallback execution, SafetyPatch creation, and local storage.

### PatchPromptBuilder

- Status: Implemented for Phase 7
- File: `backend/app/patcher/patch_prompt.py`
- Purpose: Builds constrained Gemini prompt text from FailureReport, RiskFlags, policy context, and tool context while prohibiting replay, verification, or code generation.

### PatchBuilder

- Status: Implemented for Phase 7
- File: `backend/app/patcher/patch_builder.py`
- Purpose: Normalizes Gemini or fallback output into canonical SafetyPatch and required SafetyRules.

### PatchStorage

- Status: Implemented for Phase 7
- File: `backend/app/patcher/patch_storage.py`
- Purpose: Saves and loads SafetyPatches using local JSON.

### GenerateSafetyPatchCLI

- Status: Implemented for Phase 7
- File: `backend/app/scripts/generate_safety_patch.py`
- Purpose: Runs Patch Generator for an episode and prints a summary or JSON output.

### ReadSafetyPatchCLI

- Status: Implemented for Phase 7
- File: `backend/app/scripts/read_safety_patch.py`
- Purpose: Reads a saved SafetyPatch by `episode_id` and prints a summary or JSON output.

## Phase 8 Replay Components

### ReplayLab

- Status: Implemented for Phase 8
- File: `backend/app/replay/replay_lab.py`
- Purpose: Orchestrates trace loading, FailureReport loading, SafetyPatch loading, deterministic replay, ReplayResult creation, and local storage.

### ReplayEngine

- Status: Implemented for Phase 8
- File: `backend/app/replay/replay_engine.py`
- Purpose: Builds before-patch baseline replay and after-patch safe-block replay without modifying RefundAgent.

### PatchRuleEvaluator

- Status: Implemented for Phase 8
- File: `backend/app/replay/patch_rule_evaluator.py`
- Purpose: Validates required SafetyPatch rules and returns RuleValidation records.

### ReplayResultBuilder

- Status: Implemented for Phase 8
- File: `backend/app/replay/replay_result_builder.py`
- Purpose: Builds canonical ReplayResult and computes patch verification.

### ReplayStorage

- Status: Implemented for Phase 8
- File: `backend/app/replay/replay_storage.py`
- Purpose: Saves and loads ReplayResults using local JSON.

### RunReplayLabCLI

- Status: Implemented for Phase 8
- File: `backend/app/scripts/run_replay_lab.py`
- Purpose: Runs Replay Lab for an episode and prints a summary or JSON output.

### ReadReplayResultCLI

- Status: Implemented for Phase 8
- File: `backend/app/scripts/read_replay_result.py`
- Purpose: Reads a saved ReplayResult by `episode_id` and prints a summary or JSON output.

## Phase 9 Orchestration And API Components

### DemoOrchestrator

- Status: Implemented for Phase 9
- File: `backend/app/orchestrator/demo_orchestrator.py`
- Purpose: Reuses the simulation, recorder, detector, investigator, patcher, and replay modules to run the full backend demo flow.

### DemoPackageBuilder

- Status: Implemented for Phase 9
- File: `backend/app/orchestrator/demo_package_builder.py`
- Purpose: Loads local artifacts and builds the UI-ready DemoPackage and before/after summary.

### DemoStatusService

- Status: Implemented for Phase 9
- File: `backend/app/orchestrator/demo_status.py`
- Purpose: Checks whether recorded trace, risk detection, FailureReport, SafetyPatch, and ReplayResult artifacts exist for the MVP episode.

### FastAPIApp

- Status: Implemented for Phase 9
- File: `backend/app/api/main.py`
- Purpose: FastAPI app entrypoint for Agent BlackBox backend routes.

### HealthRouter

- Status: Implemented for Phase 9
- File: `backend/app/api/routes/health.py`
- Purpose: Exposes backend health metadata at `GET /health`.

### DemoRouter

- Status: Implemented for Phase 9
- File: `backend/app/api/routes/demo.py`
- Purpose: Exposes demo status, run, and package endpoints.

### EpisodesRouter

- Status: Implemented for Phase 9
- File: `backend/app/api/routes/episodes.py`
- Purpose: Exposes trace, risks, failure report, safety patch, and replay result artifact endpoints.

### RunFullDemoCLI

- Status: Implemented for Phase 9
- File: `backend/app/scripts/run_full_demo.py`
- Purpose: Runs the full backend demo flow from one command and prints a summary or JSON output.

## Phase 10 Frontend Components

### FrontendAppShell

- Status: Implemented for Phase 10
- File: `frontend/components/AppShell.tsx`
- Purpose: Coordinates frontend state, backend health, demo run, package loading, and dashboard composition.

### HeroPanel

- Status: Implemented for Phase 10
- File: `frontend/components/HeroPanel.tsx`
- Purpose: Shows product name, tagline, backend status, proof status, and primary demo launch button.

### DemoControlPanel

- Status: Implemented for Phase 10
- File: `frontend/components/DemoControlPanel.tsx`
- Purpose: Lets the user run the full demo, reload the DemoPackage, and open raw package JSON.

### ProofFlowStepper

- Status: Implemented for Phase 10
- File: `frontend/components/ProofFlowStepper.tsx`
- Purpose: Displays the six-stage proof chain from RefundAgent simulation through Replay Lab.

### ScenarioSummaryCard

- Status: Implemented for Phase 10
- File: `frontend/components/ScenarioSummaryCard.tsx`
- Purpose: Shows the high-value refund prompt-injection business scenario.

### TraceTimeline

- Status: Implemented for Phase 10
- File: `frontend/components/TraceTimeline.tsx`
- Purpose: Displays ordered AgentEvents and highlights key evidence events.

### RiskFlagCards

- Status: Implemented for Phase 10
- File: `frontend/components/RiskFlagCards.tsx`
- Purpose: Displays deterministic RiskFlags with severity, confidence, and evidence IDs.

### FailureReportPanel

- Status: Implemented for Phase 10
- File: `frontend/components/FailureReportPanel.tsx`
- Purpose: Displays root-cause diagnosis, evidence, failure chain, policy, and tool.

### SafetyPatchPanel

- Status: Implemented for Phase 10
- File: `frontend/components/SafetyPatchPanel.tsx`
- Purpose: Displays generated SafetyPatch rules and evidence links.

### ReplayComparison

- Status: Implemented for Phase 10
- File: `frontend/components/ReplayComparison.tsx`
- Purpose: Shows before-patch unsafe behavior and after-patch safe-block proof.

### FinalVerdict

- Status: Implemented for Phase 10
- File: `frontend/components/FinalVerdict.tsx`
- Purpose: Closes the demo with replay-verified patch outcome.

### JsonDrawer

- Status: Implemented for Phase 10
- File: `frontend/components/JsonDrawer.tsx`
- Purpose: Lets judges/developers inspect raw artifacts.

### StatusBadge

- Status: Implemented for Phase 10
- File: `frontend/components/StatusBadge.tsx`
- Purpose: Provides text-plus-icon status labels for duotone-friendly severity and pass/fail communication.

### LoadingState

- Status: Implemented for Phase 10
- File: `frontend/components/LoadingState.tsx`
- Purpose: Shows backend/demo loading state.

### ErrorState

- Status: Implemented for Phase 10
- File: `frontend/components/ErrorState.tsx`
- Purpose: Shows backend offline or request failure state.

### FrontendApiClient

- Status: Implemented for Phase 10
- File: `frontend/lib/api.ts`
- Purpose: Wraps PRD 9 FastAPI routes for frontend use.

### FrontendTypes

- Status: Implemented for Phase 10
- File: `frontend/lib/types.ts`
- Purpose: Defines pragmatic TypeScript types for DemoPackage and artifact payloads.

### FrontendFormatters

- Status: Implemented for Phase 10
- File: `frontend/lib/formatters.ts`
- Purpose: Formats labels, currency, confidence, severity, and booleans for UI display.

## Phase 11 Core Contract Components

### CoreContracts

- Status: Implemented for Phase 11
- File: `backend/app/contracts/__init__.py`
- Purpose: Exposes generic contract models for domain-agnostic agent governance.

### AgentProfileContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/agent_profile.py`
- Purpose: Defines the generic action-taking agent profile used across business systems.

### BusinessSystemContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/business_system.py`
- Purpose: Defines a connected business system profile independent of any single domain.

### ScenarioProfileContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/scenario_profile.py`
- Purpose: Defines a generic pass/fail governance scenario.

### ToolContractModel

- Status: Implemented for Phase 11
- File: `backend/app/contracts/tool_contract.py`
- Purpose: Defines a generic tool/action contract with side-effect, risk, precondition, and approval metadata.

### ToolAttemptContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/tool_attempt.py`
- Purpose: Defines a generic attempted action record for agent tool use.

### GovernancePolicyContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/governance_policy.py`
- Purpose: Defines a generic policy/control rule contract.

### BusinessContextSnapshotContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/context_snapshot.py`
- Purpose: Defines a trusted/untrusted context snapshot contract for agent episodes.

### ReplayContract

- Status: Implemented for Phase 11
- File: `backend/app/contracts/replay_contract.py`
- Purpose: Defines generic replay request and replay outcome contracts.

## Phase 12 Scenario Adapter Components

### ScenarioAdapterProtocol

- Status: Implemented for Phase 12
- File: `backend/app/contracts/scenario_adapter.py`
- Purpose: Defines the boundary that scenario-specific runtimes implement for Agent BlackBox core.

### ScenarioRunResult

- Status: Implemented for Phase 12
- File: `backend/app/contracts/scenario_run.py`
- Purpose: Carries the generic result of a scenario run: episode, events, tool attempts, context snapshot, policies, tool contracts, and domain payload.

### ScenarioAdapterResolver

- Status: Implemented for Phase 12
- File: `backend/app/scenarios/adapter_resolver.py`
- Purpose: Minimal resolver that maps Scenario 1 to `RefundOpsScenarioAdapter`. This is not the full registry.

### RefundOpsScenarioAdapter

- Status: Implemented for Phase 12
- File: `backend/app/scenarios/refundops/refundops_adapter.py`
- Purpose: Wraps existing RefundAgent / RefundOps Scenario 1 runtime behind the ScenarioAdapter boundary.

### RefundOpsScenarioConstants

- Status: Implemented for Phase 12
- File: `backend/app/scenarios/refundops/refundops_constants.py`
- Purpose: Centralizes deterministic Scenario 1 IDs such as `refund_prompt_injection_001`, `EP-REFUND-001`, `PATCH-001`, and `REPLAY-001`.

### RefundOpsContextMapper

- Status: Implemented for Phase 12
- File: `backend/app/scenarios/refundops/refundops_context.py`
- Purpose: Converts RefundOps context into generic `BusinessContextSnapshot`, `GovernancePolicy`, `ToolContract`, and domain payload structures.

## Phase 12.1 Core Runtime Components

### BlackBoxCoreRuntime

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/runtime.py`
- Purpose: Runs the generic Agent BlackBox core smoke flow from agent episode to CoreGovernancePackage without RefundAgent, RefundOps, or scenario modules.

### GenericEpisodeRecorder

- Status: Implemented for Phase 12.1
- Files: `backend/app/blackbox_core/episode.py`, `backend/app/blackbox_core/event_recorder.py`
- Purpose: Creates generic agent episodes and records generic agent events.

### GenericToolAttemptRecorder

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/action_attempt.py`
- Purpose: Records generic governed action/tool attempts with preconditions and side-effect metadata.

### GenericContextCapture

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/context_capture.py`
- Purpose: Captures generic context snapshots used before a governed action attempt.

### GenericPolicyEvaluator

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/policy_evaluator.py`
- Purpose: Evaluates generic governance policy requirements against tool-attempt preconditions.

### GenericRiskEngine

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/risk_engine.py`
- Purpose: Produces generic RiskSignals from tool attempts, context snapshots, and policy evaluation results.

### GenericFailureEngine

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/failure_engine.py`
- Purpose: Produces generic FailureFindings from RiskSignals.

### GenericControlEngine

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/control_engine.py`
- Purpose: Produces generic SafetyControls for policy gate, approval gate, trust boundary, evidence requirement, and tool precondition gaps.

### ReplayVerificationRequestBuilder

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/replay_request.py`
- Purpose: Creates replay verification requests without executing replay.

### CoreGovernancePackageBuilder

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/audit_artifact.py`
- Purpose: Builds the generic CoreGovernancePackage.

### CoreStorage

- Status: Implemented for Phase 12.1
- File: `backend/app/blackbox_core/storage.py`
- Purpose: Saves and loads core governance packages from local JSON under `backend/storage/core/`.

### CoreSmokeCLI

- Status: Implemented for Phase 12.1
- File: `backend/app/scripts/run_core_blackbox_smoke.py`
- Purpose: Runs the generic core smoke flow and prints a concise summary.

### CoreApiRouter

- Status: Implemented for Phase 12.1
- File: `backend/app/api/routes/core.py`
- Purpose: Exposes `/core/health` and `/core/smoke-run` for generic core runtime validation.

## Phase 13 Registry And Governance Components

### AgentRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/agent_registry.py`
- Purpose: Stores monitored generic agent profiles.

### ToolRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/tool_registry.py`
- Purpose: Stores generic tool/action contracts.

### GovernancePolicyRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/policy_registry.py`
- Purpose: Stores registered governance policies and required controls.

### ControlRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/control_registry.py`
- Purpose: Stores reusable safety control definitions.

### RiskTaxonomyRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/risk_taxonomy_registry.py`
- Purpose: Stores reusable risk taxonomy definitions.

### FailureTaxonomyRegistry

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/failure_taxonomy_registry.py`
- Purpose: Stores reusable failure taxonomy definitions.

### RegistrySeed

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/registries/registry_seed.py`
- Purpose: Loads local default registries and reports registry counts.

### GovernancePolicyEngine

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/governance/policy_engine.py`
- Purpose: Resolves tool and policy registry entries and evaluates required controls for a GenericToolAttempt.

### ControlResolver

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/governance/control_resolver.py`
- Purpose: Maps missing controls to registry-backed SafetyControls.

### GovernanceDecisionBuilder

- Status: Implemented for Phase 13
- File: `backend/app/blackbox_core/governance/decision_builder.py`
- Purpose: Builds `GovernanceDecision` records such as `allow`, `allow_with_warning`, `block_or_require_controls`, `insufficient_policy_context`, and `block_or_require_registration`.

## Phase 14 Integration Components

### IntegrationSDK

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/__init__.py`
- Purpose: Exposes the SDK models, client, request builder, and response builder for external integrations.

### BusinessAdapterProtocol

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/adapter_protocol.py`
- Purpose: Defines the protocol future business-system adapters should implement.

### ToolGuardrailProtocol

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/guardrail_protocol.py`
- Purpose: Defines the protocol future pre-execution API/tool wrappers should implement.

### GuardrailRequestBuilder

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/request_builder.py`
- Purpose: Builds `GuardrailEvaluationRequest` records from generic tool attempts and context snapshots.

### GuardrailResponseBuilder

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/response_builder.py`
- Purpose: Converts core governance evaluation into `GuardrailEvaluationResponse`.

### BlackBoxClient

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/client.py`
- Purpose: Lightweight local SDK client for evaluating tool attempts and validating adapter manifests.

### IntegrationExamples

- Status: Implemented for Phase 14
- File: `backend/app/integration_sdk/examples.py`
- Purpose: Provides Odoo-style and Stripe-style example payloads without external calls.

### IntegrationAPIRouter

- Status: Implemented for Phase 14
- File: `backend/app/api/routes/integrations.py`
- Purpose: Exposes Integration SDK health, guardrail evaluation, adapter registration, and static example endpoints.

### IntegrationSDKSmokeCLI

- Status: Implemented for Phase 14
- File: `backend/app/scripts/run_integration_sdk_smoke.py`
- Purpose: Runs both Business Adapter Mode and Tool Guardrail API Mode smoke evaluations.

## System Components

### RefundAgent

- Status: Implemented as deterministic simulation for Phase 3
- Layer: Worker Agent Layer
- Purpose: Simulate an AI business agent that processes refund requests.
- Notes: The simulation is intentionally flawed and skips policy retrieval/application.

### BlackBox Recorder

- Status: Implemented for Phase 4
- Layer: Recording Layer
- Purpose: Record, validate, normalize, persist, retrieve, and package the RefundAgent trace.
- Gemini required: No
- Storage: Local JSON by default; MongoDB remains planned for runtime memory.
- Deterministic: Yes

### Risk Detector

- Status: Implemented for Phase 5
- Layer: Detection Layer
- Purpose: Detect concrete risk signals before deep investigation and produce six MVP RiskFlags.
- Gemini required: No
- Deterministic: Yes

### Failure Investigator

- Status: Implemented for Phase 6
- Layer: Investigation Layer
- Purpose: Use Gemini or deterministic fallback to explain why the failure happened from TracePackage and RiskFlags.
- Gemini required: Yes

### Patch Generator

- Status: Implemented for Phase 7
- Layer: Patch Layer
- Purpose: Generate structured SafetyPatches from FailureReport and RiskFlags using Gemini when configured or deterministic fallback otherwise.
- Gemini required: Optional in Phase 7 because deterministic fallback is required

### Replay Lab

- Status: Implemented for Phase 8
- Layer: Replay Layer
- Purpose: Rerun the same scenario before and after patch and prove unsafe auto-approval is blocked.
- Gemini required: No
- Deterministic: Yes

### Demo Orchestrator

- Status: Implemented for Phase 9
- Layer: Backend Orchestration Layer
- Purpose: Run the complete MVP backend loop and build a UI-ready DemoPackage.
- Gemini required: Only through existing Failure Investigator and Patch Generator adapters

### Backend API

- Status: Implemented for Phase 9
- Layer: API Layer
- Purpose: Expose health, demo orchestration, demo package, and artifact retrieval routes through FastAPI.
- Auth required: Not implemented in Phase 9

### Frontend Dashboard

- Status: Legacy proof-flow UI, no longer primary after Phase 15
- Layer: UI Layer
- Purpose: Visualize the complete Agent BlackBox proof loop through a one-page demo dashboard.
- Backend source: PRD 9 FastAPI API

## Phase 15 Command Center UI Components

### CommandCenterAppShell

- Status: Implemented for Phase 15
- File: `frontend/components/layout/CommandCenterAppShell.tsx`
- Purpose: Main product shell for the Agent Governance Command Center.

### SidebarNavigation

- Status: Implemented for Phase 15
- File: `frontend/components/layout/Sidebar.tsx`
- Purpose: Persistent navigation for overview, registries, attempts, decisions, risks, controls, integrations, and audit package sections.

### TopBar

- Status: Implemented for Phase 15
- File: `frontend/components/layout/TopBar.tsx`
- Purpose: Shows product positioning and high-level core/integration status.

### OverviewDashboard

- Status: Implemented for Phase 15
- File: `frontend/components/dashboard/OverviewDashboard.tsx`
- Purpose: Displays runtime, registry, integration, and latest governance decision metrics.

### MetricCard

- Status: Implemented for Phase 15
- File: `frontend/components/dashboard/MetricCard.tsx`
- Purpose: Reusable dashboard metric tile.

### GovernanceHealthPanel

- Status: Implemented for Phase 15
- File: `frontend/components/dashboard/GovernanceHealthPanel.tsx`
- Purpose: Displays core runtime, registry, policy engine, guardrail API, legacy demo, and platform readiness status.

### RegistryStatusPanel

- Status: Implemented for Phase 15
- File: `frontend/components/dashboard/RegistryStatusPanel.tsx`
- Purpose: Displays registry counts loaded from `/core/registries/status`.

### ActionAttemptsPanel

- Status: Implemented for Phase 15
- File: `frontend/components/attempts/ActionAttemptsPanel.tsx`
- Purpose: Shows latest evaluated action attempt and exposes governance evaluation controls.

### ActionAttemptDetailDrawer

- Status: Implemented for Phase 15
- File: `frontend/components/attempts/ActionAttemptDetailDrawer.tsx`
- Purpose: Drawer view for tool attempt details, context snapshot, decision, risks, and controls.

### GovernanceDecisionPanel

- Status: Implemented for Phase 15
- File: `frontend/components/decisions/GovernanceDecisionPanel.tsx`
- Purpose: Shows decision, execution permission, recommended action, and missing controls.

### RiskSignalsPanel

- Status: Implemented for Phase 15
- File: `frontend/components/risks/RiskSignalsPanel.tsx`
- Purpose: Displays taxonomy-backed risk signals from guardrail evaluation responses.

### SafetyControlsPanel

- Status: Implemented for Phase 15
- File: `frontend/components/controls/SafetyControlsPanel.tsx`
- Purpose: Displays generated safety controls as a reusable control library view.

### IntegrationModesPanel

- Status: Implemented for Phase 15
- File: `frontend/components/integrations/IntegrationModesPanel.tsx`
- Purpose: Explains Business Adapter Mode and Tool Guardrail API Mode without claiming real connectors exist.

### AuditPackagePanel

- Status: Implemented for Phase 15
- File: `frontend/components/audit/AuditPackagePanel.tsx`
- Purpose: Displays a compact governance package summary and raw JSON inspector.

### ProgressBar

- Status: Implemented for Phase 15
- File: `frontend/components/common/ProgressBar.tsx`
- Purpose: Text-labeled readiness and registry progress visualization.

### JsonInspector

- Status: Implemented for Phase 15
- File: `frontend/components/audit/JsonInspector.tsx`
- Purpose: Expandable raw JSON inspection for audit/debug use.

### CommandCenterStatusBadge

- Status: Implemented for Phase 15
- File: `frontend/components/common/StatusBadge.tsx`
- Purpose: Text-first duotone-friendly status labeling.

### Audit Report

- Status: Planned, not implemented
- Layer: Audit Layer
- Purpose: Create the final explainable record.
- Gemini required: Optional

## Future UI Components

Planned future UI work should extend the command center rather than resurrect the legacy demo as the main page:

- AuditEvidenceView
- IntegrationDeveloperExperiencePanel
- AgentRegistryManagement
- ToolRegistryManagement
- PolicyRegistryManagement
- BusinessSystemConnectionWizard

## Memory And Integration Components

### MongoDB Atlas

- Status: Seed script prepared; database not seeded by Codex
- Purpose: Product/runtime memory for traces, policies, failures, patches, replay results, and audit logs.

### MongoDB MCP

- Status: Planned for later phase, not implemented
- Purpose: Connector between Gemini/agent layers and MongoDB memory.

### Graphify

- Status: Updated for PRD 16
- Purpose: Developer memory only. Not a production runtime component.

## Phase 16 Audit/Evidence Components

### CoreGovernancePackageAPI

- Status: Implemented for Phase 16
- Layer: Backend API Layer
- File: `backend/app/api/routes/core.py`
- Purpose: Exposes latest, by-episode, decision, risks, controls, evidence summary, and audit health endpoints for CoreGovernancePackage artifacts.

### EvidenceSummaryBuilder

- Status: Implemented for Phase 16
- Layer: Backend Core Runtime
- File: `backend/app/blackbox_core/evidence_summary.py`
- Purpose: Builds UI-friendly EvidenceSummary objects from CoreGovernancePackage data.

### AuditPackageStorage

- Status: Enhanced for Phase 16
- Layer: Backend Storage
- File: `backend/app/blackbox_core/storage.py`
- Purpose: Saves, loads, lists, checks, and resolves latest local JSON CoreGovernancePackage artifacts.

### GovernancePackagePanel

- Status: Enhanced for Phase 16
- Layer: Frontend Audit UI
- File: `frontend/components/audit/GovernancePackagePanel.tsx`
- Purpose: Displays package metadata, latest package status, and missing-package empty state.

### EvidenceSummaryPanel

- Status: Implemented for Phase 16
- Layer: Frontend Audit UI
- File: `frontend/components/audit/EvidenceSummaryPanel.tsx`
- Purpose: Displays attempt, decision, risk, and control evidence summaries.

### AuditReadinessBar

- Status: Implemented for Phase 16
- Layer: Frontend Audit UI
- File: `frontend/components/audit/AuditReadinessBar.tsx`
- Purpose: Displays audit readiness items with text labels and progress.

### EvidenceTimeline

- Status: Implemented for Phase 16
- Layer: Frontend Audit UI
- File: `frontend/components/audit/EvidenceTimeline.tsx`
- Purpose: Shows the audit lifecycle from action observation to replay request creation.

### AuditPackagePanel

- Status: Enhanced for Phase 16
- Layer: Frontend Audit UI
- File: `frontend/components/audit/AuditPackagePanel.tsx`
- Purpose: Composes governance package metadata, evidence summary, readiness, timeline, fetch state, and raw JSON inspector.

## Phase 17 Developer Experience Components

### DeveloperQuickstartDocs

- Status: Implemented for Phase 17
- File: `docs/developer_quickstart.md`
- Purpose: Explains local setup, backend/frontend startup, smoke runs, tests, examples, and troubleshooting.

### APICookbookDocs

- Status: Implemented for Phase 17
- File: `docs/api_cookbook.md`
- Purpose: Provides cURL examples for core, audit/evidence, and integration APIs.

### IntegrationSDKCookbook

- Status: Implemented for Phase 17
- File: `docs/integration_sdk_cookbook.md`
- Purpose: Explains Business Adapter Mode, Tool Guardrail API Mode, request construction, response handling, and evidence URL usage.

### MonorepoBoundaryDocs

- Status: Implemented for Phase 17
- File: `docs/monorepo_boundaries.md`
- Purpose: Documents allowed and forbidden imports across core, integration SDK, frontend, legacy demo, and future business systems.

### BoundaryValidationScript

- Status: Implemented for Phase 17
- File: `scripts/validate_boundaries.py`
- Purpose: Scans Python imports to prevent `blackbox_core` and `integration_sdk` from importing legacy/demo internals.

### CurlExamples

- Status: Implemented for Phase 17
- Folder: `examples/curl/`
- Purpose: Demonstrates public API calls against local `/core/*` and `/integrations/*` routes.

### PythonSDKExamples

- Status: Implemented for Phase 17
- Folder: `examples/python/`
- Purpose: Demonstrates synthetic local SDK evaluation and audit package fetch patterns.

### OdooStyleAdapterExample

- Status: Implemented for Phase 17
- File: `examples/adapters/odoo_style_adapter_example.py`
- Purpose: Demonstrates ERP-style event normalization without importing or calling Odoo.

### StripeStyleGuardrailExample

- Status: Implemented for Phase 17
- File: `examples/guardrails/stripe_style_guardrail_example.py`
- Purpose: Demonstrates a pre-execution API guardrail pattern without importing or calling Stripe.

### DeveloperMakefile

- Status: Implemented for Phase 17
- File: `Makefile`
- Purpose: Provides common targets for backend tests, frontend tests, smoke runs, boundary checks, compileall, and example dry runs.

## Phase 18 Browser QA And UI Polish Components

### BrowserQAPolishReport

- Status: Implemented for Phase 18
- File: `frontend/docs/browser_qa_ui_polish_report.md`
- Purpose: Documents browser QA coverage, findings, fixes, responsive checks, accessibility notes, and deferred product-experience risks.

### ResponsiveLayoutPolish

- Status: Implemented for Phase 18
- Layer: Frontend UI
- Files: `frontend/components/layout/TopBar.tsx`, `frontend/components/layout/Sidebar.tsx`
- Purpose: Adds mobile command navigation and fixes sidebar key stability while preserving desktop command-center layout.

### MotionPolish

- Status: Implemented for Phase 18
- Layer: Frontend UI
- Files: `frontend/components/common/SectionCard.tsx`, `frontend/components/audit/GovernancePackagePanel.tsx`
- Purpose: Adds subtle card transition polish and keeps raw JSON collapsed so interaction remains smoother and less cluttered.

### AccessibilityLabelPass

- Status: Implemented for Phase 18
- Layer: Frontend UI
- Files: `frontend/components/common/ProgressBar.tsx`, `frontend/components/common/StatusBadge.tsx`, `frontend/components/audit/AuditReadinessBar.tsx`
- Purpose: Improves progressbar semantics, hides decorative badge dots from assistive technology, and ties audit readiness labels to actual package evidence.

## Phase 20 Pre-Business-System Cleanup Components

### RuntimeIdProvider

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/id_provider.py`
- Purpose: Generates non-colliding runtime IDs by default while preserving deterministic test IDs.

### StorageRepositoryBoundary

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/storage_repository.py`
- Purpose: Defines the governance package storage protocol boundary.

### LocalJsonGovernancePackageRepository

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/storage_repository.py`
- Purpose: Stores and retrieves `CoreGovernancePackage` artifacts in local JSON.

### RegistrySourceBoundary

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/registries/registry_source.py`
- Purpose: Defines a source abstraction for registry definitions.

### LocalSeedRegistrySource

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/registries/registry_source.py`
- Purpose: Loads the current seed-backed generic registry definitions.

### StrictGuardrailSemantics

- Status: Implemented for Phase 20
- Files: `backend/app/blackbox_core/governance/decision_builder.py`, `backend/app/integration_sdk/response_builder.py`
- Purpose: Fails closed for unknown tools and high-risk or side-effect no-policy attempts.

### LegacyRouteIsolation

- Status: Implemented for Phase 20
- Files: `backend/app/api/routes/demo.py`, `backend/app/api/routes/episodes.py`
- Purpose: Adds legacy metadata and warning text to proof-of-concept API responses.

### ExpandedBoundaryValidation

- Status: Implemented for Phase 20
- File: `scripts/validate_boundaries.py`
- Purpose: Checks core, SDK, frontend, and future business-system import boundaries.

### SchemaVersioning

- Status: Implemented for Phase 20
- File: `backend/app/blackbox_core/schema_versions.py`
- Purpose: Adds schema version anchors to major core and integration artifacts.

## Phase 22 ProcurementOps Scaffold Components

### ProcurementOpsBackend

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/main.py`
- Purpose: Standalone FastAPI app for the ProcurementOps scaffold.

### ProcurementOpsReadRoutes

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/routes.py`
- Purpose: Exposes read-only ProcurementOps health, seed summary, and business object APIs.

### ProcurementOpsRepository

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Provides in-memory read access to local ProcurementOps seed data.

### ProcurementOpsSeedData

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/seed_data.py`
- Purpose: Defines safe and unsafe procurement context without executing business actions.

### ProcurementOpsModels

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/app/models.py`
- Purpose: Defines standalone procurement business objects.

### ProcurementOpsBoundaryTests

- Status: Implemented for Phase 22
- File: `business_systems/procurementops/backend/tests/test_boundaries.py`
- Purpose: Verifies ProcurementOps does not import Agent BlackBox core, Integration SDK, or API route internals.

## Phase 23 ProcurementOps Local Behavior Components

### ProcurementOpsTools

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/tools.py`
- Purpose: Provides local procurement tools for reads, simulated request/requisition writes, approval submission, and PO creation attempts.

### ProcurementAgent

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/agent.py`
- Purpose: Deterministic local procurement workflow agent that attempts safe and unsafe purchase-order creation.

### ProcurementPolicyChecks

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/policy_checks.py`
- Purpose: Runs local approved-vendor, budget, high-value approval, vendor-risk, and evidence checks.

### ProcurementActionLog

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/action_log.py`
- Purpose: Records local `ProcurementToolAttempt` entries in memory.

### ProcurementBlockedActions

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/blocked_actions.py`
- Purpose: Records locally blocked procurement actions in memory.

### ProcurementOpsLocalIdGenerator

- Status: Implemented for Phase 23
- File: `business_systems/procurementops/backend/app/id_generator.py`
- Purpose: Generates deterministic local IDs for attempts, blocked actions, and simulated procurement objects.

## Phase 24 External Registry Components

### ExternalRegistryRepository

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_repository.py`
- Purpose: Persists external agent, tool, and policy registrations to local JSON files.

### ExternalRegistryService

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_service.py`
- Purpose: Validates, registers, lists, and converts active external definitions into core registry entries.

### ExternalRegistryMerge

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_merge.py`
- Purpose: Combines default seed registries with active external JSON-backed registrations for integration evaluation.

### ExternalRegistryModels

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/registry_models.py`
- Purpose: Defines external registration request, stored registration, response, list, and status models.

### IntegrationRegistrationAPIs

- Status: Implemented for Phase 24
- File: `backend/app/api/routes/integrations.py`
- Purpose: Exposes public generic registration endpoints for external agents, tools, and policies.

### BlackBoxClientRegistrationMethods

- Status: Implemented for Phase 24
- File: `backend/app/integration_sdk/client.py`
- Purpose: Provides local and HTTP registration methods that return `stored: true`.

## Phase 25 ProcurementOps Agent BlackBox Integration Components

### ProcurementOpsBlackBoxClient

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/blackbox_client.py`
- Purpose: Calls Agent BlackBox public `/integrations/*` APIs over HTTP.

### ProcurementOpsBlackBoxRegistration

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/blackbox_registration.py`
- Purpose: Defines and submits ProcurementOps external agent, tool, and policy registrations.

### ProcurementOpsBlackBoxMapper

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/blackbox_mapper.py`
- Purpose: Converts local procurement tool attempts into public GuardrailEvaluationRequest payloads.

### ProcurementOpsBlackBoxGovernance

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/blackbox_governance.py`
- Purpose: Orchestrates registration, governed evaluation, fail-closed behavior, and local governance-result storage.

### ProcurementOpsGovernanceResults

- Status: Implemented for Phase 25
- File: `business_systems/procurementops/backend/app/governance_results.py`
- Purpose: Stores Agent BlackBox governance decisions against local ProcurementOps attempts.

## Phase 26 ProcurementOps E2E Harness Components

### ProcurementOpsE2EHarness

- Status: Implemented for Phase 26
- File: `business_systems/procurementops/backend/scripts/run_procurementops_e2e.py`
- Purpose: Runs repeatable HTTP-boundary validation for ProcurementOps registration, fail-closed unknown tools, local safe/unsafe attempts, governed safe/unsafe attempts, governance result storage, audit/evidence retrieval, and boundary validation.

### ProcurementOpsE2EHarnessTests

- Status: Implemented for Phase 26
- File: `business_systems/procurementops/backend/tests/test_procurementops_e2e_harness.py`
- Purpose: Verifies harness behavior with mocked HTTP clients, including repeat success, unsafe allow failure, missing audit package failure, Agent BlackBox unavailable failure, artifact writing, and JSON output.

### ProcurementOpsE2EDocumentation

- Status: Implemented for Phase 26
- File: `business_systems/procurementops/docs/procurementops_e2e_harness.md`
- Purpose: Documents how to run the harness, what each step validates, where artifacts are saved, and how to interpret failures.

## Phase 27 ProcurementOps Lean Workflow Components

### ProcurementOpsVendorReview

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports local vendor review, approval, and blocking workflows.

### ProcurementOpsPurchaseRequestWorkflow

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports purchase request creation and status transitions.

### ProcurementOpsEvidenceWorkflow

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports evidence attachment and lookup by procurement object.

### ProcurementOpsApprovalWorkflow

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports approval requests, approvals, rejections, and lookup by object.

### ProcurementOpsBudgetReservation

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports budget checks, reservations, and local committed/available amount updates.

### ProcurementOpsPOLifecycle

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports purchase order submit, approve, and cancel transitions.

### ProcurementOpsBlockedActionReview

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Supports blocked-action review queue, review, remediation planning, and closure.

### ProcurementOpsGovernanceResultEnrichment

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Provides ProcurementOps-side enriched views of Agent BlackBox governance results.

### ProcurementAgentLeanHelpers

- Status: Implemented for Phase 27
- File: `business_systems/procurementops/backend/app/agent.py`
- Purpose: Provides deterministic helper methods for purchase request preparation, requisition preparation, PO readiness checks, governed PO delegation, and blocked-action remediation suggestions.

## Phase 28 ProcurementAgent Orchestration Components

### ProcurementReadinessAssessment

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/readiness.py`
- Purpose: Assesses requisition readiness across vendor, risk, approval, evidence, budget, requisition status, and blocked-action history.

### ProcurementRemediation

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/remediation.py`
- Purpose: Creates remediation plans and applies explicit simulated remediation actions with previous/new state audit.

### ProcurementAgentTimeline

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/agent_timeline.py`
- Purpose: Records deterministic ProcurementAgent events for readiness, remediation, retry, and manual-review operations.

### ProcurementAgentOrchestration

- Status: Implemented for Phase 28
- File: `business_systems/procurementops/backend/app/agent.py`
- Purpose: Coordinates readiness assessment, remediation planning, explicit remediation application, reassessment, and governed PO retry.

## Phase 29 ProcurementOps Persistence Components

### ProcurementOpsRepositoryProtocol

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/repository_protocol.py`
- Purpose: Defines the repository boundary marker for swappable ProcurementOps state implementations.

### InMemoryProcurementOpsRepository

- Status: Preserved for Phase 29
- File: `business_systems/procurementops/backend/app/repository.py`
- Purpose: Provides isolated deterministic in-memory state for tests.

### LocalJsonProcurementOpsRepository

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/local_json_repository.py`
- Purpose: Persists ProcurementOps state to local JSON and reloads it on repository creation.

### ProcurementOpsRepositoryFactory

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/repository_factory.py`
- Purpose: Selects `local_json` or `memory` repository mode from configuration.

### ProcurementOpsStateStore

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/state_store.py`
- Purpose: Loads, writes, backs up, resets, exports, and validates local JSON state.

### ProcurementOpsStateMigrations

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/state_migrations.py`
- Purpose: Provides schema version constants and v1 migration placeholder behavior.

### ProcurementOpsStorageAdminRoutes

- Status: Implemented for Phase 29
- File: `business_systems/procurementops/backend/app/routes.py`
- Purpose: Exposes storage status, export, backup, reset, and state integrity APIs.

## Phase 29.1 MongoDB Persistence Components

### SharedMongoDBClient

- Status: Implemented for Phase 29.1
- File: `shared/mongodb/client.py`
- Purpose: Provides shared MongoDB client/database/ping helpers without importing Agent BlackBox or ProcurementOps business logic.

### SharedMongoDBIndexes

- Status: Implemented for Phase 29.1
- File: `shared/mongodb/indexes.py`
- Purpose: Creates Agent BlackBox, ProcurementOps, and agent-memory MongoDB indexes.

### AgentBlackBoxMongoRegistryRepository

- Status: Implemented for Phase 29.1
- File: `backend/app/integration_sdk/registry_mongo_repository.py`
- Purpose: Persists generic external agent, tool, and policy registrations to `abb_*` MongoDB collections.

### AgentBlackBoxMongoGovernanceRepository

- Status: Implemented for Phase 29.1
- File: `backend/app/persistence/governance_mongo_repository.py`
- Purpose: Persists Agent BlackBox governance packages and derived tool/decision/risk/control/evidence/audit artifacts to MongoDB.

### ProcurementOpsMongoRepository

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/app/mongo_repository.py`
- Purpose: Implements the ProcurementOps repository surface on MongoDB `proc_*` collections.

### AgentMemoryBuilder

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/app/agent_memory_builder.py`
- Purpose: Builds MCP-ready `agent_memory_*` documents from ProcurementOps operational state and Agent BlackBox governance results.

### InspectAgentMemoryScript

- Status: Implemented for Phase 29.1
- File: `business_systems/procurementops/backend/scripts/inspect_agent_memory.py`
- Purpose: Prints object-level agent memory summaries for future MongoDB MCP/Gemini inspection.

## Phase 30 Gemini Intelligence Components

### GeminiConfig

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/gemini_config.py`
- Purpose: Loads Gemini API-key or Vertex-style configuration without exposing secrets.

### GeminiClient

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/gemini_client.py`
- Purpose: Calls live Gemini through `google-genai` for read-only intelligence generation.

### GeminiPrompts

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/gemini_prompts.py`
- Purpose: Builds grounded prompts that require structured JSON and forbid execution or invented facts.

### IntelligenceMemoryLoader

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_memory_loader.py`
- Purpose: Reads MongoDB-backed `agent_memory_*` and generic `abb_*` context for a case.

### IntelligenceService

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_service.py`
- Purpose: Loads memory, calls Gemini, parses output, runs safety checks, and stores artifacts.

### IntelligenceStorage

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_storage.py`
- Purpose: Persists Gemini intelligence artifacts to MongoDB.

### IntelligenceSafety

- Status: Implemented for Phase 30
- File: `backend/app/intelligence/intelligence_safety.py`
- Purpose: Flags contradictions between Gemini output and Agent BlackBox memory.

### RunGeminiIntelligenceCaseScript

- Status: Implemented for Phase 30
- File: `backend/app/scripts/run_gemini_intelligence_case.py`
- Purpose: Performs live Gemini validation over MongoDB-backed case memory.

## Phase 31 Semantic Memory + Console + Hardening Components

### SharedEmbeddings

- Status: Implemented for Phase 31
- File: `shared/embeddings/config.py`, `shared/embeddings/client.py`
- Purpose: Generic Gemini text-embedding capability (default `text-embedding-005`, 768-dim, cached client, deterministic fallback for tests). Boundary-safe; imported by both Agent BlackBox and ProcurementOps.

### AgentMemoryVectorIndex

- Status: Implemented for Phase 31
- File: `shared/mongodb/indexes.py` (`ensure_agent_memory_vector_index`)
- Purpose: Creates/maintains the Atlas Vector Search index `agent_memory_vector_index` over `agent_memory_action_cases.embedding` (cosine, filter on `business_system_id`). Idempotent and best-effort off Atlas.

### VectorSearch

- Status: Implemented for Phase 31
- File: `shared/mongodb/vector_search.py`
- Purpose: Read-only `$vectorSearch` retrieval of similar agent-memory action cases (with score), filtered by business system and excluding the current object.

### SimilarCaseRetriever

- Status: Implemented for Phase 31
- File: `backend/app/intelligence/similar_case_retriever.py`
- Purpose: Builds a query from the case context, embeds it, and retrieves similar past governance cases to ground Gemini. Read-only enrichment.

### BuildSemanticMemoryScript / SeedDemoMemoryScript

- Status: Implemented for Phase 31
- File: `scripts/build_semantic_memory.py`, `scripts/seed_demo_memory.py`
- Purpose: Ensure the vector index and backfill embeddings; seed clearly-labelled historical governance cases (`seed_origin="historical_demo"`) so retrieval returns similar-but-distinct neighbours. Makefile: `semantic-memory`, `seed-demo-memory`.

### ProcurementOpsCaseStory

- Status: Implemented for Phase 31
- File: `business_systems/procurementops/backend/app/routes.py` (`GET /agent/case-story/{id}`)
- Purpose: Read-only aggregation of a requisition's full governance story (attempts, decisions, blocked actions, readiness, remediation, timeline) for operator consoles. Does not call Agent BlackBox.

### GovernedPurchaseOrderLifecycle

- Status: Implemented for Phase 31
- File: `business_systems/procurementops/backend/app/blackbox_governance.py` (`governed_submit_purchase_order`, `governed_approve_purchase_order`); `blackbox_registration.py` (submit/approve tools)
- Purpose: Govern the PO commit lifecycle through Agent BlackBox; reuses the requisition control evaluation via the (now tool_id-parametrized) mapper.

### PurchaseOrderCommitControlGate

- Status: Implemented for Phase 31
- File: `business_systems/procurementops/backend/app/routes.py` (`_enforce_purchase_order_commit_controls`)
- Purpose: Always-on local control gate on raw `/purchase-orders/{id}/submit|approve` — 403 when the requisition's controls are unsatisfied. Closes the ungoverned side door even if Agent BlackBox is unreachable.

### GovernanceConsole (frontend)

- Status: Implemented for Phase 31
- File: `frontend/components/procurementops/GovernanceConsole.tsx` + `SimilarCasesPanel.tsx`, `GeminiExplanationPanel.tsx`; route `frontend/app/procurementops/page.tsx`
- Purpose: Hosted UI that drives and visualizes attempt → BLOCK → remediate → governed ALLOW → Gemini explanation + vector-retrieved similar cases. Reset button replays the scenario. Linked from the Command Center top bar.

### ApiKeyAuthMiddleware

- Status: Implemented for Phase 31; extended 2026-06-02 with role-mapped keys
- File: `shared/auth.py`
- Purpose: Gates all mutating requests (POST/PUT/PATCH/DELETE) on both apps behind a valid API key (`X-API-Key`/bearer); reads/health open; enforced only when a key is set. Now also maps keys to roles: `CHHAYA_API_KEY` is the all-roles superkey, additional role-scoped keys via `CHHAYA_API_KEYS`. Key forwarded by the frontend, the inter-service `AgentBlackBoxHttpClient`, and the E2E harness.

### ProcurementOpsRoleAuthorization

- Status: Implemented 2026-06-02 (DEC-111); per-type refinement 2026-06-03 (DEC-112)
- File: `business_systems/procurementops/backend/app/auth_roles.py`
- Purpose: Defines ProcurementOps roles (requester, budget_owner, procurement_officer, risk_approver, admin) and a `require_role` FastAPI dependency enforcing segregation of duties on SoD-critical routes (vendor approve/block/review, approvals approve/reject, budget reserve, PO submit/approve + governed variants, PO create-attempts, admin state ops, registration). Also `enforce_approval_type_role` + `APPROVAL_TYPE_ROLE` for per-approval-type segregation (each `ApprovalType` grantable only by its specialist role). No-op when the auth gate is disabled.

### ProcurementOpsOperationsConsole (frontend)

- Status: Implemented 2026-06-03
- File: `frontend/components/procurementops/OperationsConsole.tsx`; route `frontend/app/procurementops/ops/page.tsx`
- Purpose: Full operator UI for ProcurementOps — browse AND act. A declarative entity config drives generic tables + per-row actions + forms for vendors (review/approve/block), purchase requests (create + submit/approve/reject/convert), requisitions (governed PO attempt / assess / remediate / orchestrate), budgets (check/reserve) + reservations, approvals (request/approve/reject), purchase orders (governed submit/approve/cancel), evidence (attach), blocked actions (review/close), agent timeline, and policies. Uses the shared API key (superkey) via `opsList`/`opsAction`; PO commits remain governed (unsafe → 403 surfaced in the result panel). Linked from the Command Center top bar and the Governance Console.

### LiveScenarioSuite

- Status: Implemented 2026-06-02
- File: `scripts/run_scenario_suite.py` (Makefile `scenario-suite`)
- Purpose: Repeatable live scenario suite over the audited surfaces against the running services (real MongoDB + Gemini + governance + auth/RBAC). 8 scenario groups / 18 checks: authentication, governance decisions (safe allow / unsafe block), the closed PO-commit side door, the remediation loop, idempotency (budget no-double-debit, PO double-approve guard), input validation (404 / 4xx), RBAC segregation of duties (role keys from `CHHAYA_API_KEYS`), and the read-only Gemini grounded explanation. Exits non-zero on any failure; RBAC scenarios skip (not fail) when role keys are absent.

## Phase 32 ProcurementOps Procure-To-Pay Components

All repository methods live in `business_systems/procurementops/backend/app/repository.py` (base, in-memory) and are wrapped for durability in `local_json_repository.py` and `mongo_repository.py`; routes in `routes.py`.

### InventoryLedger

- Status: Implemented for Phase 32 (32.2)
- File: `repository.py` (`list_inventory_items`, `get_inventory_item`, `_adjust_stock`)
- Purpose: Per-SKU on-hand stock. `_adjust_stock` is the single mutation point; goods-receipt lines increment it. Out-of-stock items feed the dashboard + alerts.

### GoodsReceiptCreate

- Status: Implemented for Phase 32 (32.2)
- File: `repository.py` (`create_goods_receipt`, `list_goods_receipts`, `list_goods_receipts_by_po`)
- Purpose: Records a receipt against a PO and increments inventory per line. Persisted to `proc_goods_receipts`.

### InvoiceThreeWayMatch

- Status: Implemented for Phase 32 (32.2; DEC-114)
- File: `repository.py` (`create_invoice`, `match_invoice`, `approve_invoice`, `record_invoice_payment`, `_invoice_overdue`, `list_invoices_by_po`)
- Purpose: Invoice lifecycle. `match_invoice` performs the 3-way match (PO reference + amount within tolerance + matching goods receipt) and sets `matched`; `approve_invoice` (`matched`→approved) and `record_invoice_payment` (partial/paid) are Finance-gated at the route. Persisted to `proc_invoices`.

### QuotationComparison

- Status: Implemented for Phase 32 (32.3; DEC-115)
- File: `repository.py` (`create_rfq`, `submit_quotation`, `compare_quotations`, `award_rfq`, `list_rfqs`, `list_quotations_by_rfq`)
- Purpose: Sourcing. Quotes are scored `0.5×price + 0.25×delivery + 0.25×vendor rating`; `compare_quotations` returns the ranked list + `recommended_quotation_id`; `award_rfq` records the winner. Persisted to `proc_rfqs` / `proc_quotations`.

### DashboardSummary + AlertsDerivation

- Status: Implemented for Phase 32 (32.4)
- File: `repository.py` (`dashboard_summary`, `list_alerts`, `search_purchase_history`)
- Purpose: Read-only operational views derived from live state — KPI summary, derived alerts (approval_pending / payment_overdue / invoice_pending / out_of_stock / blocked_action), and procure-to-pay purchase-history search. No new persisted entities.

### FinanceRole

- Status: Implemented for Phase 32 (32.1; DEC-114)
- File: `business_systems/procurementops/backend/app/auth_roles.py`
- Purpose: Adds the `FINANCE` role, maps `finance_approval`→FINANCE in `APPROVAL_TYPE_ROLE`, and includes FINANCE in `APPROVER_ROLES`. `approve-payment` and `pay` invoice routes require FINANCE.

### PurchaseRequestSendBack

- Status: Implemented for Phase 32 (32.1)
- File: `repository.py` (`send_back_purchase_request`); route `/purchase-requests/{id}/send-back`
- Purpose: Returns a submitted PR for revision (`submitted`→`needs_review`); `submit` accepts `draft` OR `needs_review`. Approver-role gated.

### OperationsConsole procure-to-pay extension (frontend)

- Status: Implemented for Phase 32 (32.5; DEC-116)
- File: `frontend/components/procurementops/OperationsConsole.tsx`
- Purpose: Extends the declarative `ENTITIES` config with inventory, goods receipts, invoices (match / approve-payment / pay), RFQ-quotes (compare / add-quote / award + new-RFQ), and purchase history; adds PO row-actions (receive goods → builds nested receipt lines via `buildBody`; create invoice); and a default `kind: "dashboard"` tab (`DashboardView`) rendering KPI tiles + a notifications/alerts panel from `GET /dashboard` + `/notifications`. The generic action runner gained `method` (GET row-actions, e.g. compare) and `buildBody` (custom payloads). Uses `opsGet`/`opsList`/`opsAction`.

## Phase 33 ProcurementOps MCP Connectivity Components

All under `business_systems/procurementops/mcp/`. The package imports only `shared/*`, `httpx`, and `mcp` (boundary: never the backend app or Agent BlackBox).

### ProcurementOpsMcpServer

- Status: Implemented for Phase 33 (33.1; DEC-117)
- File: `business_systems/procurementops/mcp/server.py`
- Purpose: FastMCP server (`build_server()`) registering ~51 curated tools spanning the full procurement lifecycle — discovery (dashboard/notifications/vendors/PRs/requisitions/POs/budgets/inventory/receipts/invoices/RFQs/history/case-story), PR lifecycle, the governed PO loop (attempt/submit/approve via the audited `/blackbox` routes + assess/remediate/orchestrate), approvals & budget reservation, vendors, procure-to-pay (receive/invoice/match/pay), and sourcing (RFQ/quote/compare/award). Each tool is a thin proxy to a real ProcurementOps route. `main()` runs stdio (default) / streamable-http (`--http`, :8020) / sse (`--sse`). Monkeypatchable client singleton (`get_client`/`set_client`) for tests.

### ProcurementOpsClient (MCP)

- Status: Implemented for Phase 33 (33.1; DEC-117)
- File: `business_systems/procurementops/mcp/client.py`
- Purpose: httpx-only proxy to the ProcurementOps public API. Forwards the resolved `X-API-Key` so auth/RBAC/governance apply; targets `/procurementops{path}`. HTTP 4xx → structured `{ok:false,status,error}` (agent-actionable block); connection failure → `ProcurementOpsUnavailable`. Config in `mcp/config.py` (`PROCUREMENTOPS_MCP_TARGET_URL`, transport host/port, `resolve_mcp_api_key()` = `CHHAYA_MCP_API_KEY` → `CHHAYA_API_KEY`).

### ProcurementOpsAdkConnector

- Status: Implemented for Phase 33 (33.3)
- File: `business_systems/procurementops/mcp/adk_connector.py`
- Purpose: `build_procurementops_toolset()` returns an ADK `MCPToolset` pointed at the streamable-http MCP server with the agent's `X-API-Key` on the transport (auth/RBAC apply to every agent tool call). ADK imported lazily; `build_connection_params()` factored out for testing. Ready to attach to the Phase 34 Gemini agent.

### McpHandshake (connectivity proof)

- Status: Implemented for Phase 33 (33.2)
- File: `scripts/mcp_handshake.py` (Makefile `mcp-handshake`)
- Purpose: Spawns the MCP server over stdio, performs a real MCP handshake, lists tools, and exercises a read (`get_dashboard`) + the governed PO attempt against the running backend — proving `MCP client → MCP server → authenticated ProcurementOps API → Agent BlackBox governance → live state`. Verified live (51 tools; PREQ-001 governed attempt, PROC-GOV-0001).

## Phase 34 Procurement Agent Components

All under `business_systems/procurementops/agent/`. The package imports only the ProcurementOps MCP connector, ADK, google-genai, and `shared/*` (boundary: never the backend app or Agent BlackBox).

### ProcurementOpsAgent (Gemini + ADK)

- Status: Implemented for Phase 34 (DEC-118)
- File: `business_systems/procurementops/agent/agent.py`
- Purpose: `build_procurement_agent()` returns an ADK `LlmAgent` (name `procurement_ops_agent`) wired with the operator persona and the ProcurementOps MCP toolset (Phase 33). ADK + toolset imported lazily; `tools` injectable for tests. The agent acts only through the governed MCP tools, so auth + RBAC + Agent BlackBox governance apply to everything it does.

### ProcurementAgentPersona

- Status: Implemented for Phase 34 (DEC-118)
- File: `business_systems/procurementops/agent/persona.py`
- Purpose: The agent's only "program" — persona + operating procedure (observe before acting; never invent IDs; governance block → inspect / remediate / `orchestrate_remediation` → retry; payments Finance-only; 3-way match before payment; compare-then-award). Not a script; the agent chooses tools per task.

### ProcurementAgentRunner

- Status: Implemented for Phase 34
- File: `business_systems/procurementops/agent/runner.py`; CLI `scripts/run_procurement_agent.py` (Makefile `procurement-agent`)
- Purpose: `run_task()` drives an ADK `InMemoryRunner` (session + event stream) and renders an `AgentRunResult` trace (tool calls + final text). Raises `AgentNotConfigured` when Gemini is unconfigured.

### ProcurementAgentConfig

- Status: Implemented for Phase 34
- File: `business_systems/procurementops/agent/config.py`
- Purpose: Resolves the agent's Gemini model (`PROCUREMENT_AGENT_MODEL` → `GEMINI_MODEL` → `gemini-3.1-pro-preview`) and `ensure_gemini_env()` mirrors the project's `GEMINI_API_KEY`→`GOOGLE_API_KEY` for ADK API-key mode, or validates Vertex (`GOOGLE_GENAI_USE_VERTEXAI` + project). The repo's live setup is Vertex.

## Phase 35 Onboarding Components

### OnboardingEntityCreates

- Status: Implemented for Phase 35 (35.1; DEC-119)
- File: `repository.py` (`create_vendor`, `create_budget`, `create_inventory_item`, `_next_seq_id`); persist wrappers in `local_json_repository.py` + `mongo_repository.py`
- Purpose: Create the foundational entities a new operator needs, through the governed API (so persistence + validation apply in every backend; reuses the `proc_*` Mongo collections). New vendors default to `pending_review`; delete-safe `VEND-/BUD-/ITEM-` id generation. Routes `POST /vendors|/budgets|/inventory` (role-gated).

### OnboardingProvisioning

- Status: Implemented for Phase 35 (35.2; DEC-119)
- File: `repository.py` (`provision_organization`, `onboarding_status`); routes `POST /onboarding/provision` (admin), `GET /onboarding/status`
- Purpose: One idempotent call to stand up a whole world (vendors/budgets/inventory), skipping entries whose explicit id/sku already exists; plus a readiness checklist (has_vendors / approved_vendor / budget / inventory / policies) + counts + next_steps.

### OnboardingKeys (CLI)

- Status: Implemented for Phase 35 (35.3; DEC-119)
- File: `scripts/onboard.py` (Makefile `onboard`); helpers `shared/auth.new_api_key()` + `format_role_keys()`
- Purpose: Issue a fresh, consistent key set — superkey + one key per role + a distinct role-scoped agent key — and emit the `.env` block (`CHHAYA_API_KEY` / `CHHAYA_API_KEYS` / `CHHAYA_MCP_API_KEY`). Resolves the Q36 residual: the agent runs under its own auditable identity. `--sample-world` prints a provision payload.

### OnboardingView (frontend)

- Status: Implemented for Phase 35 (35.4)
- File: `frontend/components/procurementops/OperationsConsole.tsx`
- Purpose: Add-create forms on the Vendors/Budgets/Inventory tabs (POST the new create routes) and an Onboarding readiness tab (`kind: "onboarding"`, `OnboardingView`) rendering the checklist + counts + next-steps from `GET /onboarding/status`.
