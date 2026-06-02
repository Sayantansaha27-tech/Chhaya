# MongoDB Architecture

PRD 29.1 adds MongoDB as a first-class persistence mode without replacing the PRD 29 local JSON durability layer.

## Storage Modes

ProcurementOps supports:

- `memory` for isolated tests
- `local_json` for local restart-safe development
- `mongodb` for hackathon-grade durable operational memory

Agent BlackBox supports:

- `local_json` for existing registry and audit artifact persistence
- `mongodb` for external registry and governance artifact persistence

The recommended local default remains `local_json`. The hackathon mode is:

```bash
MONGODB_ENABLED=true
PROCUREMENTOPS_STORAGE_MODE=mongodb
AGENT_BLACKBOX_STORAGE_MODE=mongodb
```

Runtime configuration is loaded from process environment plus repo-local `.env` files when present. Secrets are not printed; status responses expose only a masked URI.

## Shared Utilities

MongoDB connection logic lives under `shared/mongodb/` so ProcurementOps does not import Agent BlackBox internals. The shared layer handles config, client creation, serialization, index setup, and health summaries.

## Collection Ownership

Agent BlackBox owns `abb_*` collections:

- external agents, tools, and policies
- tool attempts
- governance packages and decisions
- risk signals, safety controls, evidence summaries, audit events

ProcurementOps owns `proc_*` collections:

- vendors, requests, requisitions, purchase orders, budgets
- approvals, evidence, reservations
- tool attempts, blocked actions, governance results
- readiness assessments, remediation plans, agent activity events

Agent memory documents live in `agent_memory_*` collections. ProcurementOps builds these memory records from already-stored operational and governance facts.

## Prototype Limits

This is meaningful MongoDB persistence, but it is still prototype-grade. There is no auth, tenancy, deployment, production locking, or Gemini reasoning yet.
