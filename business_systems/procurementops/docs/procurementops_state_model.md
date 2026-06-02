# ProcurementOps State Model

The local JSON state file is:

```text
business_systems/procurementops/storage/state/procurementops_state.json
```

Schema version:

```text
procurementops_state.v1
```

## Top-Level Shape

```json
{
  "schema_version": "procurementops_state.v1",
  "system_id": "procurementops",
  "storage_created_at": "...",
  "storage_updated_at": "...",
  "vendors": [],
  "purchase_requests": [],
  "purchase_requisitions": [],
  "purchase_orders": [],
  "budgets": [],
  "approvals": [],
  "policies": [],
  "evidence_documents": [],
  "budget_reservations": [],
  "tool_attempts": [],
  "blocked_actions": [],
  "governance_results": [],
  "readiness_assessments": [],
  "remediation_plans": [],
  "agent_activity_events": [],
  "metadata": {}
}
```

## Metadata

Metadata includes:

```json
{
  "storage_mode": "local_json",
  "source": "seed_or_runtime",
  "last_write_reason": "record_governance_result",
  "id_counters": {}
}
```

`id_counters` lets the local ID generator continue from the last persisted value after a repository reload.

## Migration Readiness

`state_migrations.py` defines:

```text
CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION = "procurementops_state.v1"
```

Only v1 exists today. The migration hook fills missing v1-era optional collections for older local files and rejects unsupported schema versions.

## Integrity Checks

The state integrity check validates practical references:

- purchase requisitions reference existing purchase requests and vendors.
- purchase orders reference existing requisitions.
- approvals and evidence point to known procurement objects where practical.
- budget available amount matches allocated minus committed amount.
- budget reservations reference existing budgets.

The check is intentionally lightweight. It is not a production database constraint system.
