# ProcurementOps MongoDB E2E

The E2E harness can verify MongoDB persistence and MCP-ready agent memory when both services run in MongoDB mode.

## Start Services

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
venv/bin/python -m uvicorn backend.app.api.main:app --reload --port 8000
```

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

## Run Harness

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verify-mongodb --verify-agent-memory
```

For real Atlas-backed runs, use `--timeout-seconds 60` if network round trips make remediation/governance writes slower than local JSON:

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verify-mongodb --verify-agent-memory --timeout-seconds 60
```

The harness still works in local JSON mode when MongoDB is not configured.

## What MongoDB Verification Checks

- Agent BlackBox MongoDB status is connected and indexed.
- ProcurementOps MongoDB status is connected and indexed.
- external registry and governance artifacts exist in `abb_*` collections.
- ProcurementOps governance, readiness, remediation, and timeline state exists in `proc_*` collections.
- MCP-ready documents exist in `agent_memory_*` collections.

If `MONGODB_URI` is not configured, do not claim live MongoDB validation passed.
