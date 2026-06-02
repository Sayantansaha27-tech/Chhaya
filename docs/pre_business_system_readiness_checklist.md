# Pre-Business-System Readiness Checklist

## Metadata

- Product: Agent BlackBox
- Phase: PRD 19 / Phase 19
- Date: 2026-05-23
- Purpose: Decide whether Agent BlackBox is ready to start a standalone business system.

Verdict after PRD 20: Planning can begin. Implementation should still start with a dedicated business-system planning PRD, but the main cleanup gate has been completed.

## Hard Gates

These should be complete before implementing RefundOps, ProcurementOps, ClaimsOps, FinanceOps, or any standalone business system.

| Gate | Status | Notes |
| --- | --- | --- |
| Core runtime independent from legacy refund code | Passed | Boundary validation confirms `blackbox_core` does not import legacy refund/scenario modules. |
| Integration SDK independent from legacy refund code | Passed | Boundary validation confirms SDK does not import legacy refund/scenario modules. |
| Command Center no longer renders old refund demo | Passed | Browser QA confirmed active UI is Agent Governance Command Center. |
| Public product APIs identified | Passed | `/core/*` and `/integrations/*` are primary. |
| Legacy APIs documented as non-primary | Passed | `/demo/*` and legacy `/episodes/*` are documented as proof-of-concept APIs. |
| Stable generated IDs | Passed | Runtime uses generated IDs by default; deterministic IDs remain available for tests. |
| Registry persistence/source abstraction | Partial | Registry source abstraction exists; durable registry persistence is still future work. |
| Governance package repository abstraction | Passed | Local JSON is behind `GovernancePackageRepository`. |
| Strict unknown agent/tool behavior | Passed for tools | Unknown tools require registration and are not auto-added. Unknown-agent policy is still future registry work. |
| Strict no-policy behavior | Passed | High-risk or side-effect no-policy attempts cannot execute. |
| Business-system boundary validator | Passed for current repo | Validator skips absent `business_systems/` gracefully and will enforce direct-core import rules if present. |
| Package schema versioning | Passed | Core package, tool attempt, decision, evidence summary, registry status, and integration request/response artifacts include schema versions. |

## Architecture Checklist

- [x] Generic AgentEpisode model exists.
- [x] Generic ToolAttempt model exists.
- [x] ContextSnapshot model exists.
- [x] GovernanceDecision model exists.
- [x] RiskSignal model exists.
- [x] FailureFinding model exists.
- [x] SafetyControl model exists.
- [x] CoreGovernancePackage model exists.
- [x] Integration SDK request/response models exist.
- [x] Business Adapter Mode is documented.
- [x] Tool Guardrail API Mode is documented.
- [x] Business-system adapter implementation rules are enforced by boundary validation when `business_systems/` exists.
- [x] Future business systems are prevented from importing core internals directly by boundary validation when present.
- [x] Core package storage is abstracted behind a repository interface.
- [x] Registries have source abstraction.
- [ ] Registries have durable persistence beyond local seed definitions.

## API Checklist

- [x] `GET /core/health`
- [x] `POST /core/smoke-run`
- [x] `GET /core/registries/status`
- [x] `GET /core/governance-packages/latest`
- [x] `GET /core/governance-packages/{episode_id}`
- [x] `GET /core/episodes/{episode_id}/decision`
- [x] `GET /core/episodes/{episode_id}/risks`
- [x] `GET /core/episodes/{episode_id}/controls`
- [x] `GET /core/episodes/{episode_id}/evidence-summary`
- [x] `GET /core/audit-health`
- [x] `GET /integrations/health`
- [x] `POST /integrations/tool-attempts/evaluate`
- [x] `POST /integrations/adapters/register`
- [x] `GET /integrations/examples/odoo`
- [x] `GET /integrations/examples/stripe`
- [ ] Registry management APIs.
- [ ] Integration source registry APIs.
- [ ] Governance package list/search APIs.
- [ ] Public API auth/API-key strategy.

## Runtime Checklist

- [x] Core smoke run works without refund identifiers.
- [x] Integration smoke run works for business-adapter and tool-guardrail modes.
- [x] Audit package is saved and retrievable.
- [x] Evidence summary is generated.
- [x] UI can inspect audit package.
- [ ] Runtime can safely process multiple unique episodes without fixed ID collisions.
- [ ] Runtime can distinguish development smoke artifacts from real integration artifacts.
- [ ] Runtime can load non-seed policies/tools/agents.
- [ ] Runtime can persist registry changes.
- [ ] Runtime can reject unknown tools/agents in strict mode.

## Test Checklist

- [x] Backend tests pass.
- [x] Frontend tests pass.
- [x] Frontend build passes.
- [x] Boundary validation passes.
- [x] Core smoke passes.
- [x] Integration smoke passes.
- [x] Example dry-runs pass.
- [x] `project_graph.json` validates as JSON.
- [ ] Tests cover ID uniqueness.
- [ ] Tests cover strict mode for unknown tools/agents.
- [ ] Tests cover no-policy default-deny behavior if adopted.
- [ ] Tests cover registry persistence.
- [ ] Tests cover business-system boundary rules.

## UI Checklist

- [x] Main UI is Command Center, not refund demo.
- [x] Core health visible.
- [x] Registry status visible.
- [x] Integration modes visible.
- [x] Governance evaluation works.
- [x] Action attempt details work.
- [x] Risk/control/audit views render.
- [x] Integration examples are labeled example-only.
- [x] Backend offline state works.
- [x] Responsive browser checks passed.
- [ ] UI can manage agents/tools/policies.
- [ ] UI can browse multiple governance packages.
- [ ] UI can compare multiple attempts.

## Storage And MongoDB Readiness Checklist

- [x] Local JSON storage exists for current prototype.
- [x] MongoDB philosophy is documented.
- [ ] Storage repository interface exists.
- [ ] Registry repository interface exists.
- [ ] MongoDB collection model has been mapped to current core models.
- [ ] Migration/versioning policy exists.
- [ ] MCP use cases are narrowed.

MongoDB/MCP should not be added until repository interfaces and package versioning exist.

## Deployment Readiness Checklist

- [x] Backend can run locally.
- [x] Frontend can build.
- [x] Local API and UI work together.
- [ ] Dockerfile or Cloud Run service definition.
- [ ] Environment validation.
- [ ] Production CORS strategy.
- [ ] Auth/API key strategy.
- [ ] Persistent storage strategy.
- [ ] Logging/observability strategy.
- [ ] Error reporting strategy.

Deployment should wait.

## Go / No-Go

### Business-System Planning

Go.

It is safe to plan the first standalone business system, choose its boundaries, define its data model, and write an integration contract.

### Business-System Implementation

No-go until cleanup gate is complete.

The system should not yet implement a business system because fixed IDs, local seed registries, local JSON storage, and permissive unknown-tool handling would likely leak into the integration.

## Required Cleanup Before Implementation

1. Add ID generation/caller-provided ID policy.
2. Add repository interfaces for storage and registries.
3. Add package schema versioning.
4. Add strict integration evaluation mode.
5. Decide no-policy behavior for production.
6. Isolate or feature-flag legacy APIs.
7. Extend boundary validation for `business_systems/*`.
8. Add tests for the above.
