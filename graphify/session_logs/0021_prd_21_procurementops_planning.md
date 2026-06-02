# Session Log - PRD 21 ProcurementOps Planning

Date: 2026-05-25

## Scope

PRD 21 planned ProcurementOps as the first standalone business system direction.

This phase was documentation and architecture planning only.

## Boundary Confirmed

ProcurementOps is not part of Agent BlackBox.

ProcurementOps is not:

- an Agent BlackBox scenario,
- an Agent BlackBox core module,
- an Integration SDK feature,
- a `/demo/*` route,
- a frontend Command Center feature.

Future dependency direction is one-way only:

```text
ProcurementOps -> Integration SDK/Public APIs -> Agent BlackBox
```

Agent BlackBox must never depend on ProcurementOps code, data models, routes, policies, tools, folder paths, or seed data.

## Planning Docs Created

- `docs/business_systems/procurementops_selection_rationale.md`
- `docs/business_systems/procurementops_architecture_plan.md`
- `docs/business_systems/procurementops_data_model.md`
- `docs/business_systems/procurementops_policy_model.md`
- `docs/business_systems/procurementops_agent_blackbox_integration_plan.md`
- `docs/business_systems/procurementops_build_roadmap.md`

## Core Planning Decisions

- ProcurementOps selected as first standalone business system.
- Future implementation path documented as `business_systems/procurementops/`.
- No implementation folder was created in PRD 21.
- First risk story is unsafe high-value purchase order creation by ProcurementAgent.
- Safe story is low-value controlled procurement action with approved vendor, evidence, approvals, and budget checks.
- Future integration must use Integration SDK or `/integrations/tool-attempts/evaluate`.

## Object Model Planned

- Vendor
- PurchaseRequest
- PurchaseRequisition
- PurchaseOrder
- Budget
- Approval
- ProcurementPolicy
- EvidenceDocument

## Future Roadmap

- PRD 22: ProcurementOps scaffold.
- PRD 23: ProcurementOps tools and ProcurementAgent.
- PRD 24: Agent BlackBox integration.
- PRD 25: optional ProcurementOps UI or demo flow.

## Validation Notes

Validation for PRD 21 should confirm:

- six planning docs exist,
- no `business_systems/procurementops/` implementation folder exists,
- no Agent BlackBox implementation path imports or depends on ProcurementOps,
- `graphify/project_graph.json` is valid JSON,
- boundary validation passes.

## Out Of Scope

- ProcurementOps implementation.
- Business system scaffold.
- Agent BlackBox core changes.
- Integration SDK changes.
- API route changes.
- Frontend changes.
- MongoDB/MCP.
- Deployment/auth.
- Scenarios.
