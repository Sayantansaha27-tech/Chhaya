# ProcurementOps MongoDB Persistence

ProcurementOps supports MongoDB as a repository mode after PRD 29.1.

```bash
MONGODB_ENABLED=true
PROCUREMENTOPS_STORAGE_MODE=mongodb
```

The in-memory and local JSON repositories remain available for tests and local fallback.

## Collections

ProcurementOps writes `proc_*` collections:

- `proc_vendors`
- `proc_purchase_requests`
- `proc_purchase_requisitions`
- `proc_purchase_orders`
- `proc_budgets`
- `proc_budget_reservations`
- `proc_approvals`
- `proc_evidence_documents`
- `proc_tool_attempts`
- `proc_blocked_actions`
- `proc_governance_results`
- `proc_readiness_assessments`
- `proc_remediation_plans`
- `proc_agent_activity_events`

The repository seeds from ProcurementOps seed data when the MongoDB collections are empty.

## Admin API

Use:

```bash
curl http://localhost:8010/procurementops/admin/mongodb-status
```

The status response reports MongoDB enablement, connection health, collection counts, and index readiness.
It does not expose credentials. If a URI is included, it is masked.

## Boundary

ProcurementOps does not write `abb_*` collections. It calls Agent BlackBox through public HTTP APIs and stores returned governance references in its own `proc_governance_results` records.
