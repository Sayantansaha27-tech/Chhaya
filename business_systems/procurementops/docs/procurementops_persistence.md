# ProcurementOps Persistence

PRD 29 moves ProcurementOps from process-local state to a local JSON-backed repository.

This is prototype durability, not production persistence. It makes local state restart-safe while keeping ProcurementOps separate from Agent BlackBox and avoiding MongoDB, MCP, auth, deployment, or frontend work.

## Storage Mode

Default mode:

```text
PROCUREMENTOPS_STORAGE_MODE=local_json
```

Supported modes:

- `local_json`: durable local JSON file under `business_systems/procurementops/storage/state/`.
- `memory`: in-memory repository for isolated tests.
- `mongodb`: MongoDB-backed repository for hackathon persistence and agent memory.

Optional configuration:

```text
PROCUREMENTOPS_STORAGE_DIR=business_systems/procurementops/storage/state
PROCUREMENTOPS_ALLOW_STATE_RESET=false
```

## Repository Architecture

Implemented components:

- `repository_protocol.py`: repository boundary marker.
- `repository.py`: in-memory implementation used by tests.
- `local_json_repository.py`: durable local JSON implementation.
- `repository_factory.py`: chooses repository based on configuration.
- `state_store.py`: load, write, backup, reset, export, and integrity checks.
- `state_models.py`: persisted state contract.
- `state_migrations.py`: schema-version migration placeholder.

The app default repository is selected by `create_repository()`.

PRD 29.1 adds `mongo_repository.py` while keeping the same repository surface. MongoDB mode persists operational state in `proc_*` collections and refreshes MCP-ready `agent_memory_*` documents when governance, readiness, remediation, and timeline records change.

## Behavior

On startup:

1. If `procurementops_state.json` exists, ProcurementOps loads and validates it.
2. If no state file exists, ProcurementOps initializes from seed data and writes the state file.

On mutation:

1. The repository updates local state.
2. The full state snapshot is written to a temporary file.
3. The temporary file replaces `procurementops_state.json`.

This is atomic-ish for local development. There is no production-grade file locking or concurrency control.

## Persisted Objects

The persisted state includes:

- vendors
- purchase requests
- purchase requisitions
- purchase orders
- budgets
- approvals
- policies
- evidence documents
- budget reservations
- tool attempts
- blocked actions
- governance results
- readiness assessments
- remediation plans
- agent activity events

## Boundaries

ProcurementOps persists only its own state under `business_systems/procurementops/storage/state/`.

It must not read or write Agent BlackBox storage directly. Agent BlackBox must not read or write ProcurementOps storage directly.

In MongoDB mode, ProcurementOps owns `proc_*` collections. Agent BlackBox owns `abb_*` collections. ProcurementOps may store Agent BlackBox package/evidence URLs in its own governance results, but it must not mutate `abb_*` collections directly.
