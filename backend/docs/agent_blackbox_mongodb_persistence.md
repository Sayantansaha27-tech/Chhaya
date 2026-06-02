# Agent BlackBox MongoDB Persistence

Agent BlackBox can persist external registry definitions and governance artifacts to MongoDB when:

```bash
MONGODB_ENABLED=true
AGENT_BLACKBOX_STORAGE_MODE=mongodb
```

## External Registry

The MongoDB external registry repository writes:

- `abb_external_agents`
- `abb_external_tools`
- `abb_external_policies`
- `abb_registry_events`

Registrations are upserted by `source_system_id` plus the stable agent/tool/policy id. This remains generic and does not hardcode ProcurementOps.

## Governance Artifacts

The MongoDB governance repository writes:

- `abb_tool_attempts`
- `abb_governance_packages`
- `abb_governance_decisions`
- `abb_risk_signals`
- `abb_safety_controls`
- `abb_evidence_summaries`
- `abb_audit_events`

The public package and evidence-summary APIs continue loading through the storage abstraction.

## Status API

Use:

```bash
curl http://localhost:8000/core/mongodb/status
```

The route reports whether MongoDB is enabled, connected, indexed, and how many Agent BlackBox-owned documents exist.
It does not expose credentials. If a URI is included, it is masked.

## Boundary

Agent BlackBox writes only `abb_*` collections. It does not import ProcurementOps and does not write `proc_*` collections.
