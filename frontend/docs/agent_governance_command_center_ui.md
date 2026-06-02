# Agent Governance Command Center UI

PRD 15 replaces the legacy demo-centered frontend with the main Agent BlackBox product surface: an operational command center for governing action-taking AI agents.

## Purpose

The UI presents Agent BlackBox as a domain-agnostic governance platform. It focuses on:

- core runtime health,
- registry status,
- governance policy decisions,
- action attempts,
- risk signals,
- generated safety controls,
- integration modes,
- audit/package inspection,
- evidence summary inspection.

The old refund proof flow is not the main product UI. Legacy demo files may remain in the repository, but the active page renders the command center and uses `/core` plus `/integrations` APIs.

## Primary API Usage

- `GET /core/health`
- `POST /core/smoke-run`
- `GET /core/registries/status`
- `GET /integrations/health`
- `POST /integrations/tool-attempts/evaluate`
- `GET /integrations/examples/odoo`
- `GET /integrations/examples/stripe`
- `GET /core/governance-packages/latest`
- `GET /core/governance-packages/{episode_id}`
- `GET /core/episodes/{episode_id}/evidence-summary`
- `GET /core/audit-health`

The frontend does not use `/demo/run` as its primary workflow.

## Main Sections

- Overview dashboard
- Governance health
- Registry status
- Action attempts table
- Action attempt detail drawer
- Governance decision panel
- Risk signals panel
- Safety controls panel
- Integration modes panel
- Audit package JSON inspector
- Evidence summary cards
- Audit readiness bar
- Evidence timeline

## Run Locally

Start the backend:

```bash
cd backend
../venv/bin/uvicorn app.api.main:app --reload
```

Start the frontend:

```bash
cd frontend
npm run dev
```

Open:

```text
http://localhost:3000
```

## Manual Verification

1. Confirm the page opens as Agent Governance Command Center.
2. Confirm core health and registry counts load.
3. Confirm integration status loads.
4. Click `Run Governance Evaluation`.
5. Confirm an action attempt row appears.
6. Confirm decision text includes `BLOCK OR REQUIRE CONTROLS`.
7. Confirm `Can Execute: NO` is visible.
8. Confirm risk signals and safety controls render.
9. Open the action attempt detail drawer.
10. Confirm the audit package JSON inspector is available.
11. Confirm the evidence summary and readiness bar are available after a governance evaluation.

## Browser QA

PRD 18 added a dedicated browser QA and polish pass. See `frontend/docs/browser_qa_ui_polish_report.md` for tested flows, browser findings, responsive viewport results, accessibility notes, and deferred UI risks.

## Backend Offline State

To verify the offline state, stop the backend and refresh the frontend. The UI should show a backend unavailable/error state instead of rendering stale demo data.

## Developer References

- Root quickstart: `docs/developer_quickstart.md`
- API cookbook: `docs/api_cookbook.md`
- Boundary rules: `docs/monorepo_boundaries.md`

## Out Of Scope

This UI does not build RefundOps, ProcurementOps, scenarios, MongoDB/MCP, deployment, auth, or real Odoo/Stripe connectors. Odoo and Stripe references are example payloads only.
