# ProcurementOps

ProcurementOps is a standalone procurement workflow system scaffold inside the Chhaya monorepo.

It is not Agent BlackBox. It is not an Agent BlackBox scenario, demo route, core module, or Integration SDK feature.

PRD 22 created read-only business-system infrastructure. PRD 23 added local-only business behavior. PRD 25 adds governed Agent BlackBox routes through public HTTP APIs. PRD 26 adds a repeatable E2E harness for the integrated flow. PRD 27 expands ProcurementOps into a lean procurement operations system. PRD 28 adds deterministic ProcurementAgent orchestration and remediation. PRD 29 adds local JSON state durability. PRD 29.1 adds MongoDB repository mode and MCP-ready agent memory:

- procurement object models,
- seed data,
- local JSON-backed repository with in-memory repository support for tests,
- read-only FastAPI routes,
- health and seed summary endpoints,
- local procurement tools,
- deterministic ProcurementAgent behavior,
- local policy/precondition checks,
- action-attempt records,
- blocked-action records,
- Agent BlackBox registration payloads,
- governed PO attempt routes,
- local governance result storage,
- full-capacity E2E harness,
- vendor review workflow,
- purchase request lifecycle,
- evidence attachment workflow,
- requisition conversion workflow,
- approval workflow,
- budget check and reservation,
- purchase order lifecycle,
- blocked action review and remediation,
- governance result enrichment,
- ProcurementAgent readiness/remediation/timeline state,
- state export, backup, integrity, and reset-admin routes,
- MongoDB-backed repository support,
- MCP-ready `agent_memory_*` documents,
- scaffold documentation,
- boundary tests.

ProcurementOps calls Agent BlackBox only through public `/integrations/*` HTTP APIs. It does not import Agent BlackBox core, Integration SDK internals, or API route modules.

## Run

From the repo root:

```bash
./venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

Open:

```text
http://localhost:8010/procurementops/health
```

## Test

```bash
./venv/bin/python -m unittest discover business_systems/procurementops/backend/tests
```

## E2E Harness

Start Agent BlackBox on port 8000 and ProcurementOps on port 8010, then run:

```bash
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e
```

The harness checks health, unknown-tool fail-closed behavior, registration, local safe/unsafe attempts, governed safe/unsafe attempts, governance result storage, audit package retrieval, evidence summary retrieval, repeat runs, and boundary validation.

Artifacts are saved under:

```text
business_systems/procurementops/storage/e2e_runs/
```

## Boundary

For PRD 25 and PRD 26, ProcurementOps uses the public HTTP boundary only:

- no `backend.app.blackbox_core` imports,
- no `backend.app.integration_sdk` imports,
- no Agent BlackBox API route imports,
- no frontend code,
- no direct Agent BlackBox core dependency.

Future integration must follow:

```text
ProcurementOps -> Integration SDK/Public APIs -> Agent BlackBox
```

Agent BlackBox must not import ProcurementOps.

## Local Behavior Endpoints

```text
GET /procurementops/agent/profile
POST /procurementops/agent/attempt-safe-po
POST /procurementops/agent/attempt-unsafe-po
POST /procurementops/agent/attempt-create-po/{purchase_requisition_id}
GET /procurementops/action-attempts
GET /procurementops/action-attempts/{attempt_id}
GET /procurementops/blocked-actions
GET /procurementops/blocked-actions/{blocked_action_id}
```

All action responses include:

```json
{
  "agent_blackbox_evaluated": false,
  "agent_blackbox_integration": "not_implemented",
  "governance_mode": "local_procurementops_only"
}
```

## Governed Agent BlackBox Endpoints

```text
POST /procurementops/blackbox/register
POST /procurementops/blackbox/attempt-safe-po
POST /procurementops/blackbox/attempt-unsafe-po
POST /procurementops/blackbox/attempt-create-po/{purchase_requisition_id}
GET /procurementops/blackbox/governance-results
GET /procurementops/blackbox/governance-results/{governance_result_id}
GET /procurementops/blackbox/governance-results/by-attempt/{attempt_id}
```

Governed responses include Agent BlackBox decision metadata and package/evidence URLs when Agent BlackBox provides them.

## Lean Workflow APIs

PRD 27 adds operational APIs for:

- vendor review,
- purchase request submit/approve/reject,
- evidence attachment,
- purchase request conversion to requisition,
- approval request/approve/reject,
- budget check/reservation,
- purchase order submit/approve/cancel,
- blocked action review/remediation/closure,
- enriched governance result views.

Agent BlackBox still governs only `create_purchase_order` in this phase. Other workflows remain local ProcurementOps capabilities and future governance candidates.

## ProcurementAgent Orchestration

PRD 28 adds deterministic agent orchestration:

- readiness assessment for purchase requisitions,
- remediation plan creation,
- explicit remediation action application,
- audited `previous_state` and `new_state` for every mutating remediation action,
- governed PO retry after remediation,
- local ProcurementAgent activity timeline.

Key routes:

```text
POST /procurementops/agent/assess-readiness/{purchase_requisition_id}
POST /procurementops/agent/remediation-plan/{purchase_requisition_id}
POST /procurementops/remediation-plans/{remediation_plan_id}/actions/{action_id}/apply
POST /procurementops/remediation-plans/{remediation_plan_id}/apply-all
POST /procurementops/agent/retry-governed-po/{purchase_requisition_id}
POST /procurementops/agent/orchestrate-remediation/{purchase_requisition_id}
GET /procurementops/agent/timeline
```

Remediation is deterministic and simulated. It only applies approvals, vendor fixes, evidence, or budget reservations when explicitly requested. Agent BlackBox remains the final gate for governed PO creation.

## Persistence

ProcurementOps is locally durable by default:

```text
PROCUREMENTOPS_STORAGE_MODE=local_json
PROCUREMENTOPS_STORAGE_DIR=business_systems/procurementops/storage/state
PROCUREMENTOPS_ALLOW_STATE_RESET=false
```

State is stored in:

```text
business_systems/procurementops/storage/state/procurementops_state.json
```

Admin storage routes:

```text
GET /procurementops/admin/storage-status
GET /procurementops/admin/export-state
POST /procurementops/admin/backup-state
POST /procurementops/admin/reset-state
GET /procurementops/admin/state-integrity
```

MongoDB mode is available for the hackathon memory layer:

```text
MONGODB_ENABLED=true
PROCUREMENTOPS_STORAGE_MODE=mongodb
```

MongoDB status route:

```text
GET /procurementops/admin/mongodb-status
```

Inspect agent memory:

```bash
MONGODB_ENABLED=true ./venv/bin/python -m business_systems.procurementops.backend.scripts.inspect_agent_memory --object-id PREQ-002
```

Reset is blocked unless `PROCUREMENTOPS_ALLOW_STATE_RESET=true`. Local JSON and MongoDB persistence are prototype durability only; they do not add production concurrency control, auth, deployment, Gemini reasoning, or real ERP integration.
