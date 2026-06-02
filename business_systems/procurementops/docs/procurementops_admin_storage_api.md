# ProcurementOps Admin Storage API

PRD 29 adds local storage administration APIs for development and diagnosis.

These APIs are not production-secured. Reset is disabled by default because there is no auth layer.

## Storage Status

```text
GET /procurementops/admin/storage-status
```

Returns storage mode, schema version, state file existence, storage directory, entity counts, and `storage_updated_at`.

## Export State

```text
GET /procurementops/admin/export-state
```

Returns the full ProcurementOps persisted state snapshot.

Use this for local debugging and restart-durability inspection. It is not a public production export API.

## Backup State

```text
POST /procurementops/admin/backup-state
```

Creates a copy like:

```text
procurementops_state_backup_<timestamp>.json
```

under the configured storage directory.

## Reset State

```text
POST /procurementops/admin/reset-state
```

Default response:

```json
{
  "status": "blocked",
  "reason": "State reset is disabled. Set PROCUREMENTOPS_ALLOW_STATE_RESET=true for local development."
}
```

To enable reset locally:

```text
PROCUREMENTOPS_ALLOW_STATE_RESET=true
```

When enabled, reset backs up the current state and reinitializes from seed data.

## State Integrity

```text
GET /procurementops/admin/state-integrity
```

Successful response:

```json
{
  "status": "passed",
  "issues": []
}
```

If issues are found, the response includes warning records with `object_type`, `object_id`, and a short message.
