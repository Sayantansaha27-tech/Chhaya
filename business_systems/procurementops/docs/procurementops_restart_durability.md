# ProcurementOps Restart Durability

PRD 29 makes ProcurementOps restart-safe for local prototype use.

## What Should Survive

The local JSON repository persists:

- created purchase requests and requisitions
- approvals and evidence
- budget reservations
- local tool attempts and blocked actions
- Agent BlackBox governance results
- readiness assessments
- remediation plans
- ProcurementAgent timeline events

## How To Verify Manually

Start ProcurementOps:

```bash
./venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

Create state through normal APIs, for example:

```bash
curl -X POST http://localhost:8010/procurementops/agent/assess-readiness/PREQ-002
curl -X POST http://localhost:8010/procurementops/agent/remediation-plan/PREQ-002
curl http://localhost:8010/procurementops/admin/storage-status
```

Stop and restart ProcurementOps, then fetch:

```bash
curl http://localhost:8010/procurementops/readiness-assessments/by-requisition/PREQ-002
curl http://localhost:8010/procurementops/remediation-plans/by-requisition/PREQ-002
curl http://localhost:8010/procurementops/agent/timeline
```

The records should still be present.

## Programmatic Verification

The local JSON repository can be recreated against the same storage directory without restarting uvicorn. Tests and the E2E harness use that pattern to verify persisted IDs can be loaded by a fresh repository instance.

## Limitations

Local JSON persistence does not provide:

- concurrent write safety across multiple server processes
- production backup policy
- tenant isolation
- auth
- database indexes
- transactional guarantees

A future production durability phase can move the repository implementation to SQLite, Postgres, or MongoDB without changing the public ProcurementOps workflow APIs.
