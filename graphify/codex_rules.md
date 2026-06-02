# Codex Rules

These rules are mandatory for future Codex sessions in this project.

## Core Rules

1. Do not create out-of-phase application code.
2. Preserve canonical product names.
3. Do not add runtime non-Google AI dependencies.
4. Do not introduce unnecessary integrations.
5. Graphify is developer memory only.
6. MongoDB is product/runtime memory.
7. Detection and risk evaluation should be deterministic unless a later PRD explicitly changes that.
8. Failure Investigator and Patch Generator use Gemini only behind adapters with deterministic fallback.
9. Replay validation should be deterministic.
10. Automatically update Graphify after meaningful future changes.
11. Do not rename entities without updating Graphify.
12. Do not build out-of-phase features unless explicitly instructed.
13. Treat Agent BlackBox as a domain-agnostic governance runtime, not a refund-specific app.
14. Treat the old refund flow as legacy/proof-of-concept code unless a later PRD explicitly rebuilds it as a separate business-system integration.
15. Clean Agent BlackBox core is higher priority than preserving the old refund demo.

## Canonical Names

Do not rename these casually:

- Agent BlackBox
- Agent BlackBox Core
- AgentRuntimeProfile
- GenericAgentEpisode
- GenericAgentEvent
- GenericToolAttempt
- ContextSnapshot
- GenericGovernancePolicy
- PolicyEvaluationResult
- RiskSignal
- FailureFinding
- SafetyControl
- ReplayVerificationRequest
- CoreGovernancePackage
- Agent
- ToolAttempt
- GovernancePolicy
- BusinessContextSnapshot
- FailureReport
- SafetyPatch
- ReplayResult
- AuditLog
- AgentProfile
- BusinessSystemProfile
- ScenarioProfile
- ToolContract
- ReplayRequest
- ReplayOutcome
- BlackBox Recorder
- Risk Detector
- Failure Investigator
- Patch Generator
- Replay Lab
- Audit Report
- RefundAgent

## Runtime AI Rule

The submitted application runtime should use Gemini / Google Cloud AI when AI reasoning is needed.

Do not add OpenAI, Claude, Ollama, Groq, Together, Mistral API, local LLMs, or other non-Google AI services as runtime dependencies.

## Current Phase Rule

Current phase is Phase 19 - Full System Diagnosis + Architecture Readiness Audit.

Allowed Phase 19 work:

- architecture diagnosis documents,
- readiness scorecard,
- technical debt register,
- pre-business-system checklist,
- validation runs,
- Graphify updates.

Not allowed in Phase 19:

- Mini RefundOps business app,
- new business systems such as ClaimsOps, ProcurementOps, FinanceOps, ComplianceOps, or InventoryOps,
- actual Odoo connector,
- actual Stripe connector,
- scenario library,
- scenario UI,
- MongoDB-backed production registries,
- MongoDB MCP integration,
- new Gemini logic,
- deployment,
- authentication,
- generated narrative Audit Report,
- keeping the legacy refund demo as the main product UI.

Phase 19 must not add product features or refactor runtime code except for unavoidable typo/documentation fixes.

## Core Runtime Rule

`backend/app/blackbox_core/` must not import refund/scenario runtime modules.

The core runtime must be able to run without:

- RefundAgent,
- RefundOps,
- `refund_prompt_injection_001`,
- `EP-REFUND-001`,
- `propose_refund`,
- `POL-REFUND-001`,
- `PATCH-001`,
- `REPLAY-001`.

## Graphify Auto-Update Requirement

Codex must automatically update Graphify after meaningful changes in future phases.

Meaningful changes include:

- creating a new source file,
- creating a new folder,
- adding a component,
- adding an API route,
- adding a data model,
- changing architecture,
- adding a dependency,
- resolving an open question,
- changing scope,
- changing phase,
- implementing a feature,
- renaming an entity,
- changing integration strategy.

## Required Updates By Change Type

Product concept changes:

- `graphify/product_memory.md`
- `graphify/decision_log.md`
- `graphify/project_graph.json`

Scope changes:

- `graphify/constraints.md`
- `graphify/current_state.md`
- `graphify/decision_log.md`

New entity:

- `graphify/entity_registry.md`
- `graphify/data_model_registry.md`
- `graphify/project_graph.json`

New component:

- `graphify/component_registry.md`
- `graphify/project_graph.json`
- `graphify/current_state.md`

New API route:

- `graphify/api_registry.md`
- `graphify/current_state.md`

Phase starts/ends:

- `graphify/phase_registry.md`
- `graphify/current_state.md`
- `graphify/session_logs/`

Architecture decision:

- `graphify/decision_log.md`
- `graphify/project_graph.json`

New uncertainty:

- `graphify/open_questions.md`

Question resolved:

- `graphify/open_questions.md`
- `graphify/decision_log.md`
- `graphify/current_state.md`

## Before Future Coding Tasks

Codex must read:

1. `graphify/product_memory.md`
2. `graphify/constraints.md`
3. `graphify/current_state.md`
4. `graphify/entity_registry.md`
5. `graphify/codex_rules.md`

## After Future Coding Tasks

Codex must update:

1. `graphify/current_state.md`
2. relevant registry files
3. `graphify/project_graph.json` if nodes/edges changed
4. `graphify/decision_log.md` if a decision was made
5. `graphify/session_logs/` if the task was meaningful
