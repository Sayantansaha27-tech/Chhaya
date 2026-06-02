# ProcurementOps Build Roadmap

## PRD 21 - Planning

Status: this document set.

Deliverables:

- selection rationale,
- architecture plan,
- data model,
- policy model,
- Agent BlackBox integration plan,
- build roadmap.

No implementation files are created in PRD 21.

## PRD 22 - ProcurementOps Scaffold

Goal: create the standalone business-system scaffold.

Allowed future work:

- create `business_systems/procurementops/`,
- backend-only scaffold,
- data models,
- local repositories,
- seed data,
- health endpoint,
- tests,
- boundary validation updates.

Not included:

- Agent BlackBox integration,
- UI,
- MongoDB/MCP,
- auth/deployment.

## PRD 23 - ProcurementOps Tools + Agent

Goal: implement procurement tools and ProcurementAgent behavior locally inside ProcurementOps.

Expected work:

- read vendor,
- read budget,
- create purchase request,
- create requisition,
- submit requisition for approval,
- attempt create purchase order,
- safe and unsafe local action stories,
- local blocked action behavior.

Agent BlackBox integration still remains deferred unless explicitly moved into PRD 23.

## PRD 24 - Agent BlackBox Integration

Goal: connect ProcurementOps to Agent BlackBox through SDK/API.

Expected work:

- ProcurementOps adapter,
- GuardrailEvaluationRequest builder,
- call `/integrations/tool-attempts/evaluate` or local SDK client,
- handle `can_execute=false`,
- persist blocked action with package/evidence URLs,
- verify Command Center can inspect the evaluated action.

Important setup:

- register or seed `create_purchase_order` as a governed tool contract before expecting `block_or_require_controls` or `allow`.
- otherwise PRD 20 strict semantics returns `block_or_require_registration`.

## PRD 25 - Optional ProcurementOps UI / Demo Flow

Goal: add a small standalone ProcurementOps operator UI only if needed.

Potential views:

- vendors,
- purchase requests,
- requisitions,
- purchase orders,
- budgets,
- approvals,
- agent action attempts,
- blocked actions.

Agent BlackBox Command Center remains the main governance UI.

## Acceptance Criteria For ProcurementOps Program

ProcurementOps succeeds when:

- it feels like a natural procurement workflow system,
- it remains separate from Agent BlackBox,
- it owns procurement workflow state,
- it calls Agent BlackBox only through SDK/API,
- unsafe PO creation is blocked,
- safe procurement action can be allowed,
- audit evidence is available in Agent BlackBox,
- boundary validation passes,
- no Agent BlackBox core contamination occurs.
