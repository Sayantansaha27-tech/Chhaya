# ProcurementOps Governed Action Flow

PRD 25 adds governed routes while preserving the PRD 23 local-only routes.

## Local Routes

These remain local-only:

```text
POST /procurementops/agent/attempt-safe-po
POST /procurementops/agent/attempt-unsafe-po
POST /procurementops/agent/attempt-create-po/{purchase_requisition_id}
```

They return:

```json
{
  "agent_blackbox_evaluated": false,
  "agent_blackbox_integration": "not_implemented",
  "governance_mode": "local_procurementops_only"
}
```

## Governed Routes

These call Agent BlackBox through public APIs:

```text
POST /procurementops/blackbox/attempt-safe-po
POST /procurementops/blackbox/attempt-unsafe-po
POST /procurementops/blackbox/attempt-create-po/{purchase_requisition_id}
```

They return:

```json
{
  "agent_blackbox_result": {
    "agent_blackbox_evaluated": true,
    "agent_blackbox_integration": "implemented",
    "governance_mode": "agent_blackbox_evaluated"
  }
}
```

## Expected Cases

`PREQ-001` maps to satisfied controls and should return:

```text
final_outcome = governed_allowed
decision = allow
can_execute = true
```

`PREQ-002` maps to missing approval, evidence, vendor status, and vendor risk controls and should return:

```text
final_outcome = governed_blocked
decision = block_or_require_controls
can_execute = false
```

If the tool has not been registered with Agent BlackBox:

```text
final_outcome = registration_required
can_execute = false
```

If Agent BlackBox is unavailable or the response is malformed:

```text
final_outcome = governance_unavailable or governance_response_invalid
can_execute = false
```
