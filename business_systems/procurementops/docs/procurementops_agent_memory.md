# ProcurementOps Agent Memory

ProcurementOps builds MCP-ready memory documents in MongoDB from real operational and governance state.

## Collections

- `agent_memory_action_cases`
- `agent_memory_blocked_actions`
- `agent_memory_remediation_cases`
- `agent_memory_governance_summaries`

These records summarize requisition readiness, Agent BlackBox decisions, missing controls, remediation status, timeline events, and audit references.

## Creation Points

Memory is refreshed when ProcurementOps records governance results, blocked actions, readiness assessments, remediation plans, remediation updates, and timeline events.

The memory builder does not call Gemini and does not invent outcomes. It summarizes deterministic records already present in ProcurementOps and Agent BlackBox responses.

## Inspecting Memory

```bash
MONGODB_ENABLED=true \
venv/bin/python -m business_systems.procurementops.backend.scripts.inspect_agent_memory --object-id PREQ-002
```

Use `--json` for machine-readable output.

## Prototype Limits

Agent memory is designed for future MongoDB MCP and Gemini inspection. PRD 29.1 does not add model reasoning or natural-language investigation yet.
