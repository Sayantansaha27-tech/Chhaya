# ProcurementAgent Timeline

PRD 28 adds a local activity timeline for deterministic ProcurementAgent work.

The timeline is an operational audit of what the agent inspected, planned, applied, and retried. It is separate from Agent BlackBox audit packages.

## Event Types

```text
readiness_assessed
remediation_plan_created
remediation_action_applied
governed_retry_started
governed_retry_completed
manual_review_required
```

## State Audit Details

For `remediation_action_applied`, event details include:

- remediation plan ID,
- purchase requisition ID,
- action ID,
- action type,
- requirement,
- simulated human action marker,
- applied-by actor,
- `previous_state`,
- `new_state`.

This makes simulated remediation explicit and reviewable.

## Routes

```text
GET /procurementops/agent/timeline
GET /procurementops/agent/timeline/by-object/{object_type}/{object_id}
```

Production-grade user identity, auth, and durable event storage remain out of scope.
