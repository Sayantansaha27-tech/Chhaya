# Audit Evidence View

PRD 16 deepens the Command Center audit area so it fetches full governance packages instead of relying only on summary responses.

## UI Panels

The audit area includes:

- Governance package metadata,
- evidence summary cards,
- audit readiness bar,
- evidence timeline,
- raw `CoreGovernancePackage` JSON inspector,
- frontend fetch-state inspector for debugging.

## API Flow

On page load, the UI attempts:

```text
GET /core/governance-packages/latest
GET /core/episodes/{episode_id}/evidence-summary
GET /core/audit-health
```

The API client functions live in `frontend/lib/api.ts`:

- `getLatestGovernancePackage`
- `getGovernancePackage`
- `getEvidenceSummary`
- `getAuditHealth`

If no package exists, it shows:

```text
No governance package found yet. Run a governance evaluation to generate an audit-ready evidence package.
```

When the user runs a governance evaluation:

```text
POST /core/smoke-run
-> GET /core/governance-packages/{episode_id}
-> GET /core/episodes/{episode_id}/evidence-summary
```

When the user evaluates an integration example:

```text
POST /integrations/tool-attempts/evaluate
-> GET /core/governance-packages/{episode_id}
-> GET /core/episodes/{episode_id}/evidence-summary
```

## Audit Readiness

The readiness bar shows:

- package available,
- decision available,
- risks available,
- controls available,
- replay request created,
- replay verified.

Replay verification remains `not_run` in the current core runtime, so the UI honestly shows replay verification as not complete.

## Out Of Scope

The audit view does not implement a full Audit Report generator, MongoDB persistence, MCP, deployment, auth, business systems, or scenarios.

## Local Verification

```bash
cd frontend
npm run typecheck
npm test
npm run build
```

Use `Run Governance Evaluation` in the Command Center to generate a package, then confirm that evidence summary, readiness, timeline, and raw JSON all update from `/core/governance-packages/{episode_id}` and `/core/episodes/{episode_id}/evidence-summary`.
