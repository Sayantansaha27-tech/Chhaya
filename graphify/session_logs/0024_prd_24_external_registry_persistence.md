# PRD 24 - External Registry Persistence + Integration Registration

Date: 2026-05-25

## Scope

Implemented a generic Agent BlackBox external registry layer so external systems can register agents, tools, and policies before submitting tool attempts for governance evaluation.

## Implemented

- Local JSON-backed external registry repository under `backend/storage/integrations/registry/`.
- External agent, tool, and policy registration models with schema versions.
- Registration service and merge layer for default seed registries plus active external definitions.
- Public registration APIs under `/integrations/*`.
- Integration SDK client registration methods returning `stored: true`.
- Integration evaluation now loads active external definitions, while core smoke remains default-registry based.
- Tests for repository behavior, registration APIs, merge behavior, and unknown-before/registered-after evaluation flows.
- Documentation for registration flow and adapter-manifest distinction.
- Boundary validation expanded to reject ProcurementOps hardcoding in Agent BlackBox implementation paths.

## Behavior Confirmed

- Unknown external tools return `block_or_require_registration`.
- Unknown attempts do not mutate the external registry.
- Registered external tools with missing controls return `block_or_require_controls`.
- Registered external tools with satisfied controls can return `allow`.
- Inactive or revoked definitions are ignored during evaluation.
- Adapter manifest registration is not tool registration.

## Boundary Notes

- ProcurementOps was not modified.
- ProcurementOps was not integrated.
- Agent BlackBox does not import ProcurementOps.
- Agent BlackBox implementation paths do not hardcode ProcurementOps, procurement agents, procurement tools, or procurement policies.
- MongoDB, MCP, deployment, auth, and frontend UI were not added.

## Next Phase

PRD 25 - ProcurementOps Agent BlackBox Integration.
