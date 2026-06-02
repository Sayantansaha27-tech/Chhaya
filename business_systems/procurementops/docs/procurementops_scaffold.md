# ProcurementOps Scaffold

PRD 22 establishes ProcurementOps as a standalone business workflow system scaffold.

## Scope

Implemented:

- standalone FastAPI app,
- procurement Pydantic models,
- local seed data,
- repository boundary with local JSON default and in-memory test mode,
- health endpoint,
- read-only list/detail APIs,
- tests,
- boundary documentation.

Not implemented:

- ProcurementAgent behavior,
- tool execution,
- purchase order creation,
- Agent BlackBox adapter,
- Integration SDK usage,
- frontend,
- MongoDB/MCP,
- auth/deployment.

## App Identity

```json
{
  "system_id": "procurementops",
  "system_name": "ProcurementOps",
  "system_type": "standalone_business_system",
  "domain": "procure_to_pay",
  "agent_blackbox_integration": "not_implemented",
  "agent_behavior": "local_behavior_enabled",
  "storage_mode": "local_json"
}
```

## Run Command

```bash
./venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

ProcurementOps uses port `8010` in documentation to avoid clashing with the Agent BlackBox backend.
