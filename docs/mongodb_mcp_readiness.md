# MongoDB MCP Readiness

PRD 29.1 shapes MongoDB records so MongoDB MCP and Gemini can inspect real agent memory instead of transient runtime state. PRD 30 adds the first Gemini consumer of that memory.

## Memory Collections

- `agent_memory_action_cases`: action-level case summaries across readiness, governance, remediation, and audit references.
- `agent_memory_blocked_actions`: blocked-action facts and remediation review status.
- `agent_memory_remediation_cases`: remediation plans and completed/pending actions.
- `agent_memory_governance_summaries`: Agent BlackBox decisions tied back to source business objects.
- `agent_memory_intelligence_artifacts`: Gemini-generated explanations with source memory IDs, model, prompt version, parse status, and safety warnings.

The first four record types are created from deterministic ProcurementOps state and Agent BlackBox responses. Intelligence artifacts are created only by the read-only Gemini intelligence layer.

## Questions The Memory Layer Can Answer Later

- Why was `PREQ-002` blocked?
- Which controls were missing?
- What remediation was applied?
- What changed before and after remediation?
- Did the governed retry pass?
- Which actions are high-risk or repeatedly blocked?
- What audit narrative did Gemini generate from the stored context?

## Inspector

Use:

```bash
MONGODB_ENABLED=true \
venv/bin/python -m business_systems.procurementops.backend.scripts.inspect_agent_memory --object-id PREQ-002
```

If MongoDB is disabled or unconfigured, the inspector fails clearly instead of pretending memory exists.

Run live Gemini validation with:

```bash
MONGODB_ENABLED=true \
venv/bin/python -m backend.app.scripts.run_gemini_intelligence_case --object-id PREQ-002 --timeout-seconds 60
```
